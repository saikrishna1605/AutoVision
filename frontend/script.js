const video = document.getElementById("video");
const canvas = document.getElementById("canvas");
const statusText = document.getElementById("status");

let streamStarted = false;

// 1️⃣ Start camera
navigator.mediaDevices.getUserMedia({ video: true })
  .then(stream => {
    video.srcObject = stream;
    video.play();
  })
  .catch(err => {
    statusText.innerText = "Camera access denied.";
    console.error(err);
  });

// 2️⃣ Wait until video is fully ready
video.addEventListener("loadedmetadata", () => {
  if (!streamStarted) {
    streamStarted = true;
    statusText.innerText = "Camera ready.. Detecting Traffic sign ...";
    setTimeout(captureImage, 5000);
  }
});

// 3️⃣ Capture image automatically
function captureImage() {
  if (video.videoWidth === 0 || video.videoHeight === 0) {
    statusText.innerText = "Camera not ready. Please refresh.";
    return;
  }

  canvas.width = video.videoWidth;
  canvas.height = video.videoHeight;

  const ctx = canvas.getContext("2d");
  ctx.drawImage(video, 0, 0, canvas.width, canvas.height);

  canvas.toBlob(blob => {
    if (!blob) {
      statusText.innerText = "Image capture failed.";
      return;
    }

    statusText.innerText = "Image captured. Detecting traffic sign...";
    sendToBackend(blob);
  }, "image/jpeg");
}

// 4️⃣ Send image to backend
function sendToBackend(imageBlob) {
  const formData = new FormData();
  formData.append("file", imageBlob, "capture.jpg");

  fetch("http://127.0.0.1:8000/predict", {
    method: "POST",
    body: formData
  })
    .then(response => {
      if (!response.ok) {
        throw new Error("Backend returned error");
      }
      return response.json();
    })
    .then(data => {
      console.log("Backend response:", data);

      statusText.innerText =
        `Detected: ${data.label}
Confidence: ${data.confidence.toFixed(2)}
Message: ${data.message}`;
    })
    .catch(err => {
      statusText.innerText = "Backend error.";
      console.error(err);
    });
}
