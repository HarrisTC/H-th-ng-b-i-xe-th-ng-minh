import React, { useRef, useEffect, useState } from 'react';
import Webcam from 'react-webcam';
import axios from 'axios';
import './App.css';

function App() {
  const webcamRef = useRef(null);
  const [imageBase64, setImageBase64] = useState('');

  const captureFrame = async () => {
    if (webcamRef.current) {
      const imageSrc = webcamRef.current.getScreenshot();

      if (imageSrc) {
        try {
          const response = await axios.post('http://127.0.0.1:5000/upload', {
            image: imageSrc.split(',')[1] // Remove the data:image/jpeg;base64, part
          });

          console.log('Image sent successfully:', response.data);
          setImageBase64(response.data.image); // Set the received Base64 image
        } catch (error) {
          console.error('Error sending image:', error);
        }
      }
    }
  };

  useEffect(() => {
    const interval = setInterval(captureFrame, 2000); // Capture and send every 2 seconds
    return () => clearInterval(interval); // Cleanup interval on component unmount
  }, []);

  return (
    <div className="App">
      <header className="App-header">
      <h1>Bãi đỗ xe TH:</h1>
      <div className="parallel-container">
        <div className="webcam-container">
          <Webcam
            audio={false}
            ref={webcamRef}
            screenshotFormat="image/jpeg"
            width={1280/2}
            height={720/2}
          />
        </div>
        {imageBase64 && (
          <div className="received-image">
            <img src={`data:image/jpeg;base64,${imageBase64}`} alt="Received" />
          </div>
        )}
      </div>
      </header>
    </div>
  );
}

export default App;
