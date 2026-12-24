export const setToken = async (token) => {
    try {
        await localStorage.setItem("token", token);
    } catch (e) {
        console.log(e)
    }
};

export const getToken = async () => {
    try {
        const value = await localStorage.getItem("token");
        return value;
    } catch (e) {
        console.log(e)
    }
};

export const clearToken = async () => {
    try {
        await localStorage.clear();
    } catch (e) {
        console.log(e)
    }
};
