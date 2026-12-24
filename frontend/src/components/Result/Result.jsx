import styles from './Result.module.css';
import {BASE_URL} from "../../services/requests.js";

const Result = ({results}) => {
    return(
        <div className={styles.container}>
            {results?.map((image)=>{
                return (
                    <div key={image} className={styles.imageBox} style={{backgroundImage: `url(${BASE_URL}${image.img_path})`}}>
                        <div className={styles.detail}>
                            Class: {image.class}
                            <br/>
                            Distance: {image.distance}
                        </div>
                    </div>
                )
            })}
        </div>
    )
}
export default Result;