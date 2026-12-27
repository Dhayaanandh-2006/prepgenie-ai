// Choosing a photo: a pencil in the picture menu and on the profile page. In the card you move and zoom the photo as you like.
const photoCard = document.getElementById("photo-card"), photoView = photoCard.querySelector("canvas"), photoZoom = document.getElementById("photo-zoom");
const photoPlace = { image: null, x: 0, y: 0, zoom: 1 };       // x and y: the point of the photo in the middle of the circle

function drawPhoto() {
  const { image } = photoPlace, size = photoView.width, scale = size / Math.min(image.width, image.height) * photoPlace.zoom, half = size / 2 / scale;
  photoPlace.x = Math.min(Math.max(photoPlace.x, half), image.width - half);            // the photo always fills the circle
  photoPlace.y = Math.min(Math.max(photoPlace.y, half), image.height - half);
  const pen = photoView.getContext("2d");
  pen.imageSmoothingQuality = "high";
  pen.fillStyle = "#fff";
  pen.fillRect(0, 0, size, size);
  pen.drawImage(image, photoPlace.x - half, photoPlace.y - half, half * 2, half * 2, 0, 0, size, size);
}
function movePhoto(x, y) {                          // in pixels of the screen
  const { image, zoom } = photoPlace, scale = photoView.clientWidth / Math.min(image.width, image.height) * zoom;
  photoPlace.x -= x / scale;
  photoPlace.y -= y / scale;
  drawPhoto();
}
function zoomPhoto(zoom) {
  photoPlace.zoom = Math.min(Math.max(zoom, 1), 4);
  photoZoom.value = photoPlace.zoom;
  drawPhoto();
}

async function openPhoto(file) {
  try { photoPlace.image = await createImageBitmap(file); } catch { toast("This picture does not open. Choose a JPG or PNG picture."); return; }
  photoPlace.x = photoPlace.image.width / 2;
  photoPlace.y = photoPlace.image.height / 2;
  zoomPhoto(1);
  for (const menu of document.querySelectorAll(".menu")) menu.open = false;
  photoCard.showModal();
}
for (const input of document.querySelectorAll(".photo-file")) input.onchange = () => {
  const file = input.files[0];
  input.value = "";                                 // so that the same photo can be chosen again
  if (file) openPhoto(file);
};

const fingers = new Map();
photoView.onpointerdown = (event) => { photoView.setPointerCapture(event.pointerId); fingers.set(event.pointerId, event); };
photoView.onpointermove = (event) => {
  const old = fingers.get(event.pointerId);
  if (!old) return;
  const other = [...fingers.values()].find((finger) => finger.pointerId !== event.pointerId);
  if (other) {                                      // two fingers zoom
    const apart = (finger) => Math.hypot(finger.clientX - other.clientX, finger.clientY - other.clientY);
    zoomPhoto(photoPlace.zoom * apart(event) / Math.max(apart(old), 1));
  } else movePhoto(event.clientX - old.clientX, event.clientY - old.clientY);
  fingers.set(event.pointerId, event);
};
photoView.onpointerup = photoView.onpointercancel = (event) => fingers.delete(event.pointerId);
photoView.addEventListener("wheel", (event) => { event.preventDefault(); zoomPhoto(photoPlace.zoom * (event.deltaY < 0 ? 1.08 : 1 / 1.08)); }, { passive: false });
photoView.onkeydown = (event) => {
  const step = { ArrowLeft: [-10, 0], ArrowRight: [10, 0], ArrowUp: [0, -10], ArrowDown: [0, 10] }[event.key];
  if (step) { event.preventDefault(); movePhoto(...step); }
};
photoZoom.oninput = () => zoomPhoto(Number(photoZoom.value));

// Only the part inside the circle is sent. Drawing it again also removes hidden details, such as the place where it was taken.
async function savePhoto(text, message) {
  const { photo } = await api("/profile/photo", { photo: text });
  if (photo) for (const spot of document.querySelectorAll(".me .face")) spot.replaceChildren(el("img", { src: photo, alt: "" }));
  document.dispatchEvent(new CustomEvent("photochange", { detail: photo }));       // the profile page draws its big picture again
  toast(message);
}
const savePhotoButton = document.getElementById("photo-save"), photoProblem = document.getElementById("photo-problem");
savePhotoButton.onclick = async () => {
  savePhotoButton.disabled = true;
  photoProblem.textContent = "";
  try { await savePhoto(photoView.toDataURL("image/jpeg", 0.85).split(",")[1], "Your photo is saved."); photoCard.close(); } catch (error) { photoProblem.textContent = error.message; }
  savePhotoButton.disabled = false;
};
for (const button of photoCard.querySelectorAll("[data-close]")) button.onclick = () => photoCard.close();
photoCard.onclose = () => { photoProblem.textContent = ""; fingers.clear(); };
