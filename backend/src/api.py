from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from PIL import Image, ImageOps
import os
from typing import List, Dict
import uvicorn
import numpy as np
import torch
from torch.autograd import Variable

from search import SearchEngine
from color import Color
from edge import Edge
from HOG import HOG
from resnet import ResNetFeat, RES_model, pick_layer, d_type, use_gpu, means, ResidualNet
from fusion import FeatureFusion
from DB import Database

app = FastAPI(
    title="CBIR API",
    description="Content-Based Image Retrieval API with multiple feature extractors",
    version="1.0.0"
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allows all origins
    allow_credentials=True,
    allow_methods=["*"],  # Allows all methods
    allow_headers=["*"],  # Allows all headers
)

# Initialize database and feature extractors
db = Database()
search_engine = SearchEngine()

# Mount the database directory to serve static files
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
BACKEND_DIR = os.path.dirname(SCRIPT_DIR)
DB_DIR = os.path.join(BACKEND_DIR, 'database')
app.mount("/images", StaticFiles(directory=DB_DIR), name="images")

class BaseSearcher:
    def __init__(self, name: str):
        self.name = name
        self.samples = None
        
    def search(self, img: np.ndarray, top_k: int = 5) -> List[Dict]:
        """Base search method to be implemented by each searcher"""
        raise NotImplementedError
        
    def _calculate_distances(self, query_hist, samples, top_k: int = 5) -> List[Dict]:
        """Calculate distances and return top_k results"""
        distances = []
        for sample in samples:
            if d_type == 'd1':
                dist = float(np.sum(np.abs(query_hist - sample['hist'])))  # Convert to Python float
            elif d_type == 'cosine':
                dist = float(1 - np.dot(query_hist, sample['hist']) / (np.linalg.norm(query_hist) * np.linalg.norm(sample['hist'])))  # Convert to Python float
            else:
                raise ValueError('Unknown distance type: {}'.format(d_type))
            distances.append((dist, sample))
        
        distances.sort(key=lambda x: x[0])
        similar_images = []
        for dist, sample in distances[:top_k]:
            # Cached absolute paths may belong to a different installation.
            rel_path = f"{sample['cls']}/{os.path.basename(sample['img'])}"
            similar_images.append({
                'img_path': f"/images/{rel_path}",
                'class': sample['cls'],
                'distance': float(dist)  # Ensure distance is Python float
            })
        return similar_images

class ColorSearcher(BaseSearcher):
    def __init__(self):
        super().__init__("color")
        self.extractor = Color()
        self.samples = self.extractor.make_samples(db, verbose=True)
        
    def search(self, img: np.ndarray, top_k: int = 5) -> List[Dict]:
        query_hist = self.extractor.histogram(img)
        return self._calculate_distances(query_hist, self.samples, top_k)

class EdgeSearcher(BaseSearcher):
    def __init__(self):
        super().__init__("edge")
        self.extractor = Edge()
        self.samples = self.extractor.make_samples(db, verbose=True)
        
    def search(self, img: np.ndarray, top_k: int = 5) -> List[Dict]:
        query_hist = self.extractor.histogram(img)
        return self._calculate_distances(query_hist, self.samples, top_k)

class HOGSearcher(BaseSearcher):
    def __init__(self):
        super().__init__("hog")
        self.extractor = HOG()
        self.samples = self.extractor.make_samples(db, verbose=True)
        
    def search(self, img: np.ndarray, top_k: int = 5) -> List[Dict]:
        query_hist = self.extractor.histogram(img)
        return self._calculate_distances(query_hist, self.samples, top_k)

class ResNetSearcher(BaseSearcher):
    def __init__(self):
        super().__init__("resnet")
        self.model = ResidualNet(model=RES_model)
        self.model.eval()
        if use_gpu:
            self.model = self.model.cuda()
        self.extractor = ResNetFeat()
        self.samples = self.extractor.make_samples(db, verbose=True)
        
    def search(self, img: np.ndarray, top_k: int = 5) -> List[Dict]:
        img = img[:, :, ::-1]  # switch to BGR
        img = np.transpose(img, (2, 0, 1)) / 255.
        img[0] -= means[0]  # reduce B's mean
        img[1] -= means[1]  # reduce G's mean
        img[2] -= means[2]  # reduce R's mean
        img = np.expand_dims(img, axis=0)
        
        if use_gpu:
            inputs = Variable(torch.from_numpy(img).cuda().float())
        else:
            inputs = Variable(torch.from_numpy(img).float())
            
        query_hist = self.model(inputs)[pick_layer]
        query_hist = query_hist.data.cpu().numpy().flatten()
        query_hist /= np.sum(query_hist)  # normalize
        
        return self._calculate_distances(query_hist, self.samples, top_k)

class FusionSearcher(BaseSearcher):
    def __init__(self):
        super().__init__("fusion")
        self.fusion = FeatureFusion(features=['res', 'hog', 'color'])
        self.samples = self.fusion.make_samples(db, verbose=True)
        
    def search(self, img: np.ndarray, top_k: int = 5) -> List[Dict]:
        # Extract features for each feature type
        query_feats = []
        
        # ResNet features
        res_model = ResidualNet(model=RES_model)
        res_model.eval()
        if use_gpu:
            res_model = res_model.cuda()
        img_res = img[:, :, ::-1]  # switch to BGR
        img_res = np.transpose(img_res, (2, 0, 1)) / 255.
        img_res[0] -= means[0]  # reduce B's mean
        img_res[1] -= means[1]  # reduce G's mean
        img_res[2] -= means[2]  # reduce R's mean
        img_res = np.expand_dims(img_res, axis=0)
        if use_gpu:
            inputs = Variable(torch.from_numpy(img_res).cuda().float())
        else:
            inputs = Variable(torch.from_numpy(img_res).float())
        res_hist = res_model(inputs)[pick_layer]
        res_hist = res_hist.data.cpu().numpy().flatten()
        res_hist /= np.sum(res_hist)  # normalize
        query_feats.append(res_hist)
        
        # HOG features
        hog = HOG()
        hog_hist = hog.histogram(img)
        query_feats.append(hog_hist)
        
        # Color features
        color = Color()
        color_hist = color.histogram(img)
        query_feats.append(color_hist)
        
        # Concatenate all features
        query_hist = np.concatenate(query_feats)
        
        return self._calculate_distances(query_hist, self.samples, top_k)

# Initialize all searchers
searchers = {
    "color": ColorSearcher(),
    "edge": EdgeSearcher(),
    "hog": HOGSearcher(),
    "resnet": ResNetSearcher(),
    "fusion": FusionSearcher()
}

@app.post("/search/{method}")
async def search_image(
    method: str,
    file: UploadFile = File(...),
    top_k: int = 5
) -> JSONResponse:
    """
    Search for similar images using the specified method.
    
    Methods available:
    - color: Color histogram features only
    - edge: Edge features only
    - hog: HOG features only
    - resnet: ResNet features only
    - fusion: Combined ResNet, HOG, and Color features
    """
    if method not in searchers:
        raise HTTPException(status_code=400, detail=f"Invalid method. Choose from: {list(searchers.keys())}")
    
    try:
        with Image.open(file.file) as source:
            source.thumbnail((512, 512))
            image = ImageOps.exif_transpose(source).convert("RGB")
            # Each of the 10 x 10 edge regions needs at least 2 x 2 pixels.
            if min(image.size) < 20:
                image = image.resize(tuple(max(20, n) for n in image.size))
            img = np.asarray(image)
    except (OSError, ValueError, Image.DecompressionBombError) as exc:
        raise HTTPException(status_code=400, detail="Invalid or unsupported image") from exc

    with torch.inference_mode():
        results = searchers[method].search(img, top_k)
    return JSONResponse({
        "method": method,
        "query_image": file.filename,
        "results": results
    })

@app.get("/methods")
async def get_methods() -> JSONResponse:
    """Get list of available search methods"""
    return JSONResponse({
        "methods": list(searchers.keys()),
        "descriptions": {
            "color": "Color histogram features only",
            "edge": "Edge features only",
            "hog": "HOG features only",
            "resnet": "ResNet features only",
            "fusion": "Combined ResNet, HOG, and Color features"
        }
    })

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000) 