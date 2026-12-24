import './App.css'
import {Input, MainContainer, Result} from "./components/index.js";
import {useState} from "react";

const App = () => {
    const [results, setResults] = useState([]);
    const [selectedModel, setSelectedModel] = useState('fusion');
    const [file, setFile] = useState();



    return (
        <MainContainer selectedModel={selectedModel} file={file}>
            <Input setResults={setResults} selectedModel={selectedModel} setSelectedModel={setSelectedModel} file={file} setFile={setFile}/>
            <Result results={results}/>
        </MainContainer>

    )
}

export default App
