import {aGet, aPost} from "./requests";


export const getMethods = (onSuccess, onFailed) => {
    aGet(
        `/methods/`,
        (res) => onSuccess(res),
        (error) => onFailed(error)
    );
};


export const search = (method, file, onSuccess, onFailed) => {
    if (!file || !(file instanceof Blob)) {
        onFailed(new Error('Invalid file provided'));
        return;
    }

    const formData = new FormData();
    formData.append('file', file);
    
    aPost(
        `/search/${method}?top_k=5`,
        formData,
        (res) => onSuccess(res),
        (error) => onFailed(error),
        true // Set isMultipart to true
    );
};

