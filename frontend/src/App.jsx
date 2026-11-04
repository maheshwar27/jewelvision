
import { useEffect, useState } from "react";

const API_URL = import.meta.env.VITE_API_BASE_URL;

function App() {
  const [backendStatus, setBackendStatus] = useState("Checking...");
  const [selectedFile, setSelectedFile] = useState(null);
  const [previewUrl, setPreviewUrl] = useState("");
  const [results, setResults] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  // Check whether the backend is available
  useEffect(() => {
    fetch(`${API_URL}/health`)
      .then((response) => {
        if (!response.ok) {
          throw new Error("Backend unavailable");
        }
        return response.json();
      })
      .then((data) => {
        setBackendStatus(data.status);
      })
      .catch(() => {
        setBackendStatus("Backend unavailable");
      });
  }, []);

  // Clean up preview URLs when the selected image changes
  useEffect(() => {
    return () => {
      if (previewUrl) {
        URL.revokeObjectURL(previewUrl);
      }
    };
  }, [previewUrl]);

  // Handle image selection
  function handleImageChange(event) {
    const file = event.target.files[0];

    if (!file) return;

    if (!file.type.startsWith("image/")) {
      setError("Please select a valid image.");
      return;
    }

    setSelectedFile(file);
    setPreviewUrl(URL.createObjectURL(file));
    setResults([]);
    setError("");
  }

  // Send the selected image to FastAPI
  async function handleSearch() {
    if (!selectedFile) {
      setError("Please select an image first.");
      return;
    }

    setLoading(true);
    setError("");
    setResults([]);

    try {
      const formData = new FormData();

      formData.append("file", selectedFile);

      const response = await fetch(
        `${API_URL}/api/search/`,
        {
          method: "POST",
          body: formData,
        }
      );

      const data = await response.json();

      if (!response.ok) {
        throw new Error(
          data.detail || "Image search failed."
        );
      }

      setResults(data.results || []);

    } catch (err) {
      setError(err.message || "Something went wrong.");
    } finally {
      setLoading(false);
    }
  }

  return (
    <div style={styles.page}>
      <header style={styles.header}>
        <h1 style={styles.title}>JewelVision</h1>
        <p style={styles.subtitle}>
          AI-Powered Jewelry Image Similarity Search
        </p>

        <p>
          Backend Status:{" "}
          <span
            style={{
              color:
                backendStatus === "healthy"
                  ? "green"
                  : "red",
              fontWeight: "bold",
            }}
          >
            {backendStatus}
          </span>
        </p>
      </header>

      <main style={styles.main}>
        <section style={styles.uploadSection}>
          <h2>Find Similar Jewelry</h2>

          <p>
            Upload a necklace or ring image to discover
            visually similar jewelry.
          </p>

          <input
            type="file"
            accept="image/*"
            onChange={handleImageChange}
          />

          {previewUrl && (
            <div style={styles.previewContainer}>
              <h3>Selected Image</h3>

              <img
                src={previewUrl}
                alt="Selected jewelry"
                style={styles.previewImage}
              />

              <p>{selectedFile?.name}</p>
            </div>
          )}

          <button
            onClick={handleSearch}
            disabled={!selectedFile || loading}
            style={{
              ...styles.button,
              opacity: !selectedFile || loading ? 0.6 : 1,
            }}
          >
            {loading ? "Searching..." : "Find Similar Jewelry"}
          </button>

          {loading && (
            <p>Generating embeddings and searching images...</p>
          )}

          {error && (
            <p style={styles.error}>{error}</p>
          )}
        </section>

        {results.length > 0 && (
          <section style={styles.resultsSection}>
            <h2>Similar Jewelry Results</h2>

            <p>
              Found {results.length} similar images.
            </p>

            <div style={styles.resultsGrid}>
              {results.map((result) => {
                const similarity = (
                  (1 - result.distance) * 100
                ).toFixed(1);

                return (
                  <div
                    key={result.id}
                    style={styles.resultCard}
                  >
                    <img
                      src={`${API_URL}/api/images/${result.id}`}
                      alt={result.filename}
                      style={styles.resultImage}
                    />

                    <div style={styles.resultDetails}>
                      <h3>{result.filename}</h3>

                      <p>Category: {result.category}</p>

                      <p>
                        Similarity: {similarity}%
                      </p>
                    </div>
                  </div>
                );
              })}
            </div>
          </section>
        )}
      </main>
    </div>
  );
}

const styles = {
  page: {
    minHeight: "100vh",
    backgroundColor: "#f5f5f5",
    fontFamily: "Arial, sans-serif",
    color: "#222",
  },

  header: {
    textAlign: "center",
    padding: "30px 20px",
    backgroundColor: "#ffffff",
    borderBottom: "1px solid #ddd",
  },

  title: {
    margin: "0 0 8px",
    fontSize: "36px",
  },

  subtitle: {
    color: "#666",
  },

  main: {
    maxWidth: "1100px",
    margin: "30px auto",
    padding: "0 20px",
  },

  uploadSection: {
    backgroundColor: "#ffffff",
    padding: "30px",
    borderRadius: "10px",
    textAlign: "center",
    boxShadow: "0 2px 8px rgba(0,0,0,0.08)",
  },

  previewContainer: {
    margin: "25px 0",
  },

  previewImage: {
    width: "220px",
    height: "220px",
    objectFit: "contain",
    border: "1px solid #ddd",
    borderRadius: "8px",
    backgroundColor: "#fafafa",
  },

  button: {
    display: "block",
    margin: "20px auto 0",
    padding: "12px 25px",
    backgroundColor: "#222",
    color: "#fff",
    border: "none",
    borderRadius: "6px",
    cursor: "pointer",
    fontSize: "16px",
  },

  error: {
    color: "red",
    marginTop: "15px",
  },

  resultsSection: {
    marginTop: "35px",
  },

  resultsGrid: {
    display: "grid",
    gridTemplateColumns: "repeat(auto-fit, minmax(220px, 1fr))",
    gap: "20px",
  },

  resultCard: {
    backgroundColor: "#ffffff",
    borderRadius: "10px",
    overflow: "hidden",
    boxShadow: "0 2px 8px rgba(0,0,0,0.08)",
  },

  resultImage: {
    width: "100%",
    height: "230px",
    objectFit: "contain",
    backgroundColor: "#fafafa",
  },

  resultDetails: {
    padding: "15px",
  },
};

export default App;
