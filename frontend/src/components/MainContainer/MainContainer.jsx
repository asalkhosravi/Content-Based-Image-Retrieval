import styles from './MainContainer.module.css';
import { useState, useEffect } from 'react';

const MainContainer = ({children, selectedModel, file}) => {
    const [imageUrl, setImageUrl] = useState(null);

    useEffect(() => {
        if (file) {
            const url = URL.createObjectURL(file);
            setImageUrl(url);
            // Cleanup function to revoke the URL when component unmounts or file changes
            return () => URL.revokeObjectURL(url);
        } else {
            setImageUrl(null);
        }
    }, [file]);

    return (
        <section className={styles.container}>
            <div className={styles.title}>
                <h1>Content Based Image Retrieval</h1>
                <p>By Asal Khosravi</p>
                <div className={styles.detail}>
                    <p>Selected Method: {selectedModel}</p>
                    <p>Query Image:</p>
                    {imageUrl && (
                        <div className={styles.imagePreview}>
                            <img src={imageUrl} alt="Query preview" />
                        </div>
                    )}
                </div>
            </div>

            <div className={styles.grid}></div>
            {children}
        </section>
    )
}
export default MainContainer