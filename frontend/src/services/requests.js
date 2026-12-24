import Axios from "axios";
import { getToken } from "./auth";

// Use backend service name for Docker container communication
// Use window.location.hostname for browser access from other devices
const getBaseUrl = () => {
    // If we're in a browser, use the current hostname
    if (typeof window !== 'undefined') {
        const hostname = window.location.hostname;
        // If accessing from localhost, use the backend service name
        if (hostname === 'localhost' || hostname === '127.0.0.1') {
            return 'http://backend:8000/';
        }
        // Otherwise, use the current hostname with port 8000
        return `http://${hostname}:8000/`;
    }
    // Default fallback for non-browser environments
    return 'http://backend:8000/';
};

export const BASE_URL = `http://${window.location.hostname}:8000`;

const wrapRequest = (request, onSuccess, onFailed) => {
    request
        .then((response) => {
            if (
                response.status === 200 ||
                response.status === 201 ||
                response.status === 202 ||
                response.status === 203 ||
                response.status === 204
            ) {
                onSuccess(response.data);
            } else onFailed();
        })
        .catch((reason) => {
            if (
                reason?.response?.status === 401 &&
                !window.location.href.includes("auth")
            ) {
                localStorage.clear();
                window.location.replace("/auth");
            }
            onFailed(reason);
        });
};
const getAuthConfig = (token, isMultipart = false) => {
    const headers = {
        Authorization: "Bearer " + token,
    };
    
    if (isMultipart) {
        headers['Content-Type'] = 'multipart/form-data';
    }
    
    return { headers };
};


export const postLogin = (url, data, onSuccess, onFailed) => {
    wrapRequest(
        Axios.post(BASE_URL + url, data),
        (res) => {
            onSuccess(res);
        },
        onFailed
    );
};

// Non-authenticated request functions
export const get = (url, onSuccess, onFailed) => {
    wrapRequest(
        Axios.get(BASE_URL + url),
        onSuccess,
        onFailed
    );
};

export const post = (url, data, onSuccess, onFailed) => {
    wrapRequest(
        Axios.post(BASE_URL + url, data),
        (res) => {
            onSuccess(res);
        },
        onFailed
    );
};

export const put = (url, data, onSuccess, onFailed) => {
    wrapRequest(
        Axios.put(BASE_URL + url, data),
        (res) => {
            onSuccess(res);
        },
        onFailed
    );
};

export const del = (url, onSuccess, onFailed) => {
    wrapRequest(
        Axios.delete(BASE_URL + url),
        (res) => {
            onSuccess(res);
        },
        onFailed
    );
};

// Authenticated request functions (original)
export const aGet = (url, onSuccess, onFailed) => {
    getToken().then((value) =>
        wrapRequest(
            Axios.get(BASE_URL + url, getAuthConfig(value)),
            onSuccess,
            onFailed
        )
    );
};

export const aPost = (url, data, onSuccess, onFailed, isMultipart = false) => {
    getToken().then((value) =>
        wrapRequest(
            Axios.post(BASE_URL + url, data, getAuthConfig(value, isMultipart)),
            (res) => {
                onSuccess(res);
            },
            onFailed
        )
    );
};

export const aPut = (url, data, onSuccess, onFailed) => {
    getToken().then((value) =>
        wrapRequest(
            Axios.put(BASE_URL + url, data, getAuthConfig(value)),
            (res) => {
                onSuccess(res);
            },
            onFailed
        )
    );
};

export const aDel = (url, onSuccess, onFailed) => {
    getToken().then((value) =>
        wrapRequest(
            Axios.delete(BASE_URL + url, getAuthConfig(value)),
            (res) => {
                onSuccess(res);
            },
            onFailed
        )
    );
};
