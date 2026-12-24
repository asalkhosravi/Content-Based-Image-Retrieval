import styles from './Input.module.css';
import { useState, useCallback, useRef, useEffect } from 'react';
import {getMethods, search} from "../../services/api.js";

const Input = ({ onFileDrop, setResults , selectedModel, setSelectedModel,file, setFile}) => {
    const [isDragging, setIsDragging] = useState(false);
    const [fileName, setFileName] = useState('');
    const [isDropdownOpen, setIsDropdownOpen] = useState(false);
    const [methods, setMethods] = useState([]);
    const fileInputRef = useRef(null);
    const dropdownRef = useRef(null);

    // Close dropdown when clicking outside
    useEffect(() => {
        const handleClickOutside = (event) => {
            if (dropdownRef.current && !dropdownRef.current.contains(event.target)) {
                setIsDropdownOpen(false);
            }
        };

        document.addEventListener('mousedown', handleClickOutside);
        return () => document.removeEventListener('mousedown', handleClickOutside);
    }, []);

    const handleDragEnter = useCallback((e) => {
        e.preventDefault();
        e.stopPropagation();
        setIsDragging(true);
    }, []);

    const handleDragLeave = useCallback((e) => {
        e.preventDefault();
        e.stopPropagation();
        setIsDragging(false);
    }, []);

    const handleDragOver = useCallback((e) => {
        e.preventDefault();
        e.stopPropagation();
    }, []);

    const handleDrop = useCallback((e) => {
        e.preventDefault();
        e.stopPropagation();
        setIsDragging(false);

        const files = e.dataTransfer.files;
        console.log('Dropped files:', files);
        if (files && files.length > 0) {
            const file = files[0];
            console.log('Setting dropped file:', file);
            setFile(file);
            setFileName(file.name);
            if (onFileDrop) {
                onFileDrop(file);
            }
        }
    }, [onFileDrop]);

    const handleFileSelect = useCallback((e) => {
        const files = e.target.files;
        console.log('Selected files:', files);
        if (files && files.length > 0) {
            const file = files[0];
            console.log('Setting file:', file);
            setFile(file);
            setFileName(file.name);
            if (onFileDrop) {
                onFileDrop(file);
            }
        }
    }, [onFileDrop]);

    const handleUploadClick = useCallback(() => {
        fileInputRef.current?.click();
    }, []);

    const handleSubmit = useCallback(() => {
        setResults([])
        console.log('File state:', file);
        console.log('File type:', file?.type);
        console.log('Is Blob:', file instanceof Blob);
        
        if (!file) {
            console.error('No file selected');
            return;
        }

        search(selectedModel ?? 'fusion', file, (data) => {

           setResults(data.results);
            console.log('Search results:', data.results);
        }, (err) => {
            console.error('Error during search:', err);
        });
    }, [file, selectedModel]);

    const handleModelSelect = useCallback((model) => {
        setSelectedModel(model);
        setIsDropdownOpen(false);
        console.log(model)
    }, []);

    const handleClear = useCallback(() => {
        setResults([])
        setFileName('');
        setFile(null)
        if (onFileDrop) {
            onFileDrop(null);
        }
    }, [onFileDrop]);


    useEffect(() => {
        getMethods(
            (data) => setMethods(data.methods),
            (err) => console.error('Error fetching methods:', err)
        )
    }, []);

    return (
        <div>
            <div 
                className={`${styles.poda}`}
                onDragEnter={handleDragEnter}
                onDragLeave={handleDragLeave}
                onDragOver={handleDragOver}
                onDrop={handleDrop}
            >
                <div className={styles.glow} />
                <div className={styles.darkBorderBg} />
                <div className={styles.darkBorderBg} />
                <div className={styles.darkBorderBg} />
                <div className={styles.white} />
                <div className={styles.border} />
                <div className={`${styles.main}`}>
                    <div className={styles.modelContainer}>
                        <div className={styles.modelBorder}/>
                        <div 
                            ref={dropdownRef}
                            className={styles.modelIcon} 
                            onClick={() => setIsDropdownOpen(!isDropdownOpen)}
                            style={{ cursor: 'pointer' }}
                        >
                            <svg 
                                preserveAspectRatio="none" 
                                height={27} 
                                width={27} 
                                viewBox="0 0 24 24"
                                fill="none"
                            >
                                <path
                                    d="M4 6H20M4 12H20M4 18H20"
                                    stroke="#d6d6e6"
                                    strokeWidth={1.5}
                                    strokeLinecap="round"
                                    strokeLinejoin="round"
                                />
                            </svg>
                            <div
                                className={styles.dropdown}
                                data-open={isDropdownOpen}
                            >
                                {methods.map((method) => (
                                    <div className={styles.dropdownItem}
                                         key={method}
                                         onClick={() => handleModelSelect(method)}>{method?.charAt(0).toUpperCase() + method?.slice(1)}</div>
                                ))}
                            </div>
                        </div>
                    </div>
                    <input
                        placeholder={isDragging? 'Drop your image here' : 'Drag & Drop image here'}
                        type="text"
                        name="text"
                        className={`${styles.input} ${isDragging ? styles.dragging : ''}`}
                        readOnly
                        disabled
                        value={fileName}
                    />
                    <input
                        type="file"
                        ref={fileInputRef}
                        onChange={handleFileSelect}
                        style={{ display: 'none' }}
                        accept="image/*"
                    />
                    <div className={styles.inputMask}/>
                    <div className={styles.pinkMask}/>
                    <div className={styles.buttonContainer}>
                        <div className={styles.filterBorder}/>
                        <div className={styles.filterIcon} onClick={handleUploadClick} style={{ cursor: 'pointer' }}>
                            <svg 
                                preserveAspectRatio="none" 
                                height={27} 
                                width={27} 
                                viewBox="0 0 24 24"
                                fill="none"
                            >
                                <path
                                    d="M12 16L12 8M12 8L15 11M12 8L9 11"
                                    stroke="#d6d6e6"
                                    strokeWidth={1.5}
                                    strokeLinecap="round"
                                    strokeLinejoin="round"
                                />
                                <path
                                    d="M3 15V16C3 18.2091 4.79086 20 7 20H17C19.2091 20 21 18.2091 21 16V15"
                                    stroke="#d6d6e6"
                                    strokeWidth={1.5}
                                    strokeLinecap="round"
                                    strokeLinejoin="round"
                                />
                            </svg>
                        </div>

                        <div className={styles.clearBorder}/>
                        <div 
                            className={`${styles.clearIcon} ${!fileName ? styles.disabled : ''}`} 
                            onClick={handleClear}
                            style={{ cursor: fileName ? 'pointer' : 'not-allowed' }}
                        >
                            <svg 
                                preserveAspectRatio="none" 
                                height={27} 
                                width={27} 
                                viewBox="0 0 24 24"
                                fill="none"
                            >
                                <path
                                    d="M6 18L18 6M6 6L18 18"
                                    stroke="#d6d6e6"
                                    strokeWidth={1.5}
                                    strokeLinecap="round"
                                    strokeLinejoin="round"
                                />
                            </svg>
                        </div>

                        <div className={styles.submitBorder}/>
                        <div 
                            className={`${styles.submitIcon} ${!fileName ? styles.disabled : ''}`} 
                            onClick={handleSubmit}
                            style={{ cursor: fileName ? 'pointer' : 'not-allowed' }}
                        >
                            <svg 
                                preserveAspectRatio="none" 
                                height={27} 
                                width={27} 
                                viewBox="0 0 24 24"
                                fill="none"
                            >
                                <path
                                    d="M5 12H19M19 12L12 5M19 12L12 19"
                                    stroke="#d6d6e6"
                                    strokeWidth={1.5}
                                    strokeLinecap="round"
                                    strokeLinejoin="round"
                                />
                            </svg>
                        </div>
                    </div>
                    <div className={styles.searchIcon}>
                        <svg
                            xmlns="http://www.w3.org/2000/svg"
                            width="24"
                            viewBox="0 0 24 24"
                            strokeWidth="2"
                            strokeLinejoin="round"
                            strokeLinecap="round"
                            height="24"
                            fill="none"
                            className={`${styles.feather} ${styles.featherSearch}`}
                        >
                            <circle stroke="url(#search)" r="8" cy="11" cx="11"></circle>
                            <line
                                stroke="url(#searchl)"
                                y2="16.65"
                                y1="22"
                                x2="16.65"
                                x1="22"
                            ></line>
                            <defs>
                                <linearGradient gradientTransform="rotate(50)" id="search">
                                    <stop stopColor="#f8e7f8" offset="0%"></stop>
                                    <stop stopColor="#b6a9b7" offset="50%"></stop>
                                </linearGradient>
                                <linearGradient id="searchl">
                                    <stop stopColor="#b6a9b7" offset="0%"></stop>
                                    <stop stopColor="#837484" offset="50%"></stop>
                                </linearGradient>
                            </defs>
                        </svg>
                    </div>
                </div>
            </div>
        </div>
    );
}


export default Input;
