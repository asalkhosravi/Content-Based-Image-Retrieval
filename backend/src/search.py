import os
import numpy as np
import imageio.v2 as imageio
import torch
from torch.autograd import Variable

from fusion import FeatureFusion
from color import Color
from HOG import HOG
from resnet import ResNetFeat, RES_model, pick_layer, d_type, use_gpu, means, ResidualNet
from DB import Database

class SearchEngine:
    def __init__(self):
        """Initialize the search engine with fused features"""
        self.db = Database()
        # Initialize feature fusion with ResNet, HOG, and Color features
        self.fusion = FeatureFusion(features=['res', 'hog', 'color'])
        # Pre-compute features for all database images
        self.samples = self.fusion.make_samples(self.db, verbose=True)
        
    def search(self, query_img_path, top_k=5):
        """
        Search for similar images in the database using fused features.
        
        Args:
            query_img_path: Path to the query image
            top_k: Number of similar images to return
            
        Returns:
            List of dictionaries containing similar image info and similarity scores
        """
        if not os.path.exists(query_img_path):
            raise FileNotFoundError(f"Query image not found: {query_img_path}")
            
        # Load and process query image
        img = imageio.imread(query_img_path)
        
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
        
        # Calculate distances and find similar images
        distances = []
        for sample in self.samples:
            if d_type == 'd1':
                dist = np.sum(np.abs(query_hist - sample['hist']))
            elif d_type == 'cosine':
                dist = 1 - np.dot(query_hist, sample['hist']) / (np.linalg.norm(query_hist) * np.linalg.norm(sample['hist']))
            else:
                raise ValueError('Unknown distance type: {}'.format(d_type))
            distances.append((dist, sample))
        
        # Sort by distance and return top_k results
        distances.sort(key=lambda x: x[0])
        similar_images = []
        for dist, sample in distances[:top_k]:
            similar_images.append({
                'img_path': sample['img'],
                'class': sample['cls'],
                'distance': dist
            })
        
        return similar_images

def main():
    # Example usage
    search_engine = SearchEngine()
    
    # Use a test image from the beaches category
    query_img = "src/test.jpg"
    
    try:
        similar_images = search_engine.search(query_img, top_k=5)
        
        print("\nSimilar images found:")
        for i, result in enumerate(similar_images, 1):
            print(f"{i}. Image: {result['img_path']}")
            print(f"   Class: {result['class']}")
            print(f"   Distance: {result['distance']:.4f}")
            print()
            
    except FileNotFoundError as e:
        print(f"Error: {e}")
    except Exception as e:
        print(f"An error occurred: {e}")

if __name__ == "__main__":
    main() 