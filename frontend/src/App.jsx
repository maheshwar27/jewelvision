import { useEffect, useState } from "react";

function App() {
  const [backendStatus, setBackendStatus] = useState("Checking...");

  useEffect(() => {
    fetch("http://localhost:8000/health")
      .then((response) => response.json())
      .then((data) => {
        setBackendStatus(data.status);
      })
      .catch(() => {
        setBackendStatus("Backend unavailable");
      });
  }, []);

  return (
    <div>
      <h1>JewelVision</h1>
      <p>Image Similarity Search</p>

      <h2>Backend Status</h2>
      <p>{backendStatus}</p>
    </div>
  );
}

export default App;