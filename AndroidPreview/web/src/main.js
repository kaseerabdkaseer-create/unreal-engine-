import * as THREE from "three";
import { OrbitControls } from "three/addons/controls/OrbitControls.js";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";

const EXPECTED_ASSET_COUNT = 24;
const canvas = document.getElementById("scene-canvas");
const viewport = document.getElementById("viewport");
const list = document.getElementById("asset-list");
const searchInput = document.getElementById("search");
const countNode = document.getElementById("asset-count");
const totalNode = document.getElementById("catalog-total");
const titleNode = document.getElementById("selected-title");
const categoryNode = document.getElementById("selected-category");
const descriptionNode = document.getElementById("selected-description");
const filenameNode = document.getElementById("asset-filename");
const loadingOverlay = document.getElementById("loading-overlay");
const loadingMessage = document.getElementById("loading-message");

const state = {
  items: [],
  filter: "all",
  query: "",
  selected: null,
  model: null
};

let scene;
let camera;
let renderer;
let controls;
let loader;

function setLoading(visible, message) {
  loadingMessage.textContent = message || "جارٍ تحميل النموذج...";
  loadingOverlay.classList.toggle("hidden", !visible);
}

function showError(message) {
  setLoading(true, message);
}

function initScene() {
  scene = new THREE.Scene();
  scene.background = new THREE.Color(0x0b1422);

  camera = new THREE.PerspectiveCamera(38, 1, 0.01, 1000);

  renderer = new THREE.WebGLRenderer({
    canvas,
    antialias: true,
    alpha: false,
    powerPreference: "low-power"
  });
  renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 1.5));
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure = 1.1;

  scene.add(new THREE.HemisphereLight(0xc8e3ff, 0x182536, 1.8));

  const keyLight = new THREE.DirectionalLight(0xffffff, 2.4);
  keyLight.position.set(7, 10, 6);
  scene.add(keyLight);

  const fillLight = new THREE.DirectionalLight(0x74c9d2, 1.0);
  fillLight.position.set(-7, 4, -5);
  scene.add(fillLight);

  const rimLight = new THREE.DirectionalLight(0x9bb7ff, 0.8);
  rimLight.position.set(2, 5, -8);
  scene.add(rimLight);

  const grid = new THREE.GridHelper(48, 48, 0x30445b, 0x1b2b3d);
  grid.position.y = -0.025;
  grid.material.transparent = true;
  grid.material.opacity = 0.48;
  scene.add(grid);

  controls = new OrbitControls(camera, renderer.domElement);
  controls.enableDamping = true;
  controls.dampingFactor = 0.075;
  controls.enablePan = true;
  controls.rotateSpeed = 0.7;
  controls.zoomSpeed = 0.85;
  controls.minDistance = 1;
  controls.maxDistance = 120;
  controls.maxPolarAngle = Math.PI * 0.49;

  loader = new GLTFLoader();

  const resize = () => {
    const width = Math.max(1, viewport.clientWidth);
    const height = Math.max(1, viewport.clientHeight);
    renderer.setSize(width, height, false);
    camera.aspect = width / height;
    camera.updateProjectionMatrix();
  };

  if ("ResizeObserver" in window) {
    new ResizeObserver(resize).observe(viewport);
  } else {
    window.addEventListener("resize", resize);
  }
  resize();

  renderer.setAnimationLoop(() => {
    controls.update();
    renderer.render(scene, camera);
  });
}

function disposeModel(object) {
  if (!object) return;
  object.traverse((node) => {
    if (!node.isMesh) return;
    if (node.geometry) node.geometry.dispose();
    const materials = Array.isArray(node.material) ? node.material : [node.material];
    materials.forEach((material) => {
      if (!material) return;
      Object.values(material).forEach((value) => {
        if (value && value.isTexture) value.dispose();
      });
      material.dispose();
    });
  });
  scene.remove(object);
}

function categoryLabel(item) {
  if (item.type === "industrial") return "الفصيل الصناعي · INDUSTRIAL";
  if (item.type === "rapid") return "فصيل الحركة السريعة · RAPID";
  if (item.type === "signal") return "فصيل الإشارة والتقنية · SIGNAL";
  return "وحدة FRONTLINE";
}

function renderList() {
  list.innerHTML = "";
  const visible = state.items.filter((item) => {
    const matchesType = state.filter === "all" || item.type === state.filter;
    const searchText = (item.title + " " + item.name).toLowerCase();
    const matchesSearch = !state.query || searchText.includes(state.query);
    return matchesType && matchesSearch;
  });

  countNode.textContent = String(visible.length);
  if (!visible.length) {
    const empty = document.createElement("div");
    empty.className = "loading-list";
    empty.textContent = "لا توجد عناصر مطابقة.";
    list.appendChild(empty);
    return;
  }

  visible.forEach((item) => {
    const button = document.createElement("button");
    button.type = "button";
    button.className = "asset-card" + (state.selected?.name === item.name ? " active" : "");

    const image = document.createElement("img");
    image.className = "asset-thumb";
    image.src = item.preview;
    image.alt = "";
    image.loading = "lazy";

    const copy = document.createElement("span");
    copy.className = "asset-card-copy";

    const title = document.createElement("span");
    title.className = "asset-card-title";
    title.textContent = item.title;

    const subtitle = document.createElement("span");
    subtitle.className = "asset-card-subtitle";
    subtitle.textContent = item.name;

    const arrow = document.createElement("span");
    arrow.className = "asset-card-arrow";
    arrow.textContent = "‹";

    copy.append(title, subtitle);
    button.append(image, copy, arrow);
    button.addEventListener("click", () => selectItem(item));
    list.appendChild(button);
  });
}

function frameModel(object) {
  const bounds = new THREE.Box3().setFromObject(object);
  const size = bounds.getSize(new THREE.Vector3());
  const center = bounds.getCenter(new THREE.Vector3());
  const span = Math.max(size.x, size.y, size.z, 1);

  object.position.x -= center.x;
  object.position.z -= center.z;
  object.position.y -= bounds.min.y;

  const targetHeight = Math.max(size.y * 0.42, 0.25);
  controls.target.set(0, targetHeight, 0);

  camera.near = Math.max(span / 1000, 0.01);
  camera.far = span * 100;
  camera.position.set(span * 1.45, Math.max(span * 0.92, 0.8), span * 1.7);
  camera.updateProjectionMatrix();

  controls.minDistance = Math.max(span * 0.55, 0.5);
  controls.maxDistance = span * 10;
  controls.update();
}

function selectItem(item) {
  state.selected = item;
  renderList();

  titleNode.textContent = item.title;
  categoryNode.textContent = categoryLabel(item);
  descriptionNode.textContent = item.description || "نموذج ثلاثي الأبعاد من مكتبة FRONTLINE.";
  filenameNode.textContent = item.name + ".glb";
  setLoading(true, "جارٍ تحميل " + item.title + "...");

  if (state.model) {
    disposeModel(state.model);
    state.model = null;
  }

  loader.load(
    item.model,
    (gltf) => {
      state.model = gltf.scene;
      state.model.traverse((node) => {
        if (node.isMesh) {
          node.castShadow = false;
          node.receiveShadow = false;
        }
      });
      scene.add(state.model);
      frameModel(state.model);
      setLoading(false);
    },
    undefined,
    (error) => {
      console.error("Model load failed:", item.name, error);
      showError("تعذر تحميل هذا النموذج. جرّب عنصراً آخر.");
    }
  );
}

function wireControls() {
  document.querySelectorAll(".filter").forEach((button) => {
    button.addEventListener("click", () => {
      document.querySelectorAll(".filter").forEach((node) => node.classList.remove("active"));
      button.classList.add("active");
      state.filter = button.dataset.filter;
      renderList();
    });
  });

  searchInput.addEventListener("input", () => {
    state.query = searchInput.value.trim().toLowerCase();
    renderList();
  });

  document.getElementById("reset-camera").addEventListener("click", () => {
    if (state.selected) selectItem(state.selected);
  });
}

async function start() {
  try {
    initScene();
    wireControls();

    const response = await fetch("data/catalog.json");
    if (!response.ok) throw new Error("Catalog request failed: " + response.status);

    const catalog = await response.json();
    state.items = Array.isArray(catalog.items) ? catalog.items : [];
    if (state.items.length !== EXPECTED_ASSET_COUNT) {
      throw new Error("Expected " + EXPECTED_ASSET_COUNT + " models, found " + state.items.length);
    }

    totalNode.textContent = state.items.length + " نموذجاً ثلاثي الأبعاد";
    renderList();
    if (state.items.length) selectItem(state.items[0]);
  } catch (error) {
    console.error(error);
    showError("تعذر فتح مكتبة النماذج. أعد تثبيت نسخة المعاينة.");
  }
}

start();
