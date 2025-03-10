export default function Home() {
  const videoUrl = "http://127.0.0.1:5000/video_feed";

  return (
    <div style={{ textAlign: "center" }}>
      <h1>Live Video Deteksi Wajah</h1>
      <img
        src={videoUrl}
        alt="Video Stream"
        style={{ width: "80%", border: "2px solid #333" }}
      />
    </div>
  );
}
