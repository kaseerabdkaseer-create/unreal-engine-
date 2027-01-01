import * as THREE from "three";
import { OrbitControls } from "three/addons/controls/OrbitControls.js";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";
const EXPECTED_ASSET_COUNT=88;
const EXPECTED_TYPES={building:47,vehicle:8,environment:9,army_unit:24};
const canvas=document.getElementById("scene-canvas"),viewport=document.getElementById("viewport");
const list=document.getElementById("asset-list"),searchInput=document.getElementById("search");
const countNode=document.getElementById("asset-count"),totalNode=document.getElementById("catalog-total");
const titleNode=document.getElementById("selected-title"),categoryNode=document.getElementById("selected-category");
const descriptionNode=document.getElementById("selected-description"),filenameNode=document.getElementById("asset-filename");
const loadingOverlay=document.getElementById("loading-overlay"),loadingMessage=document.getElementById("loading-message");
const state={items:[],filter:"all",query:"",selected:null,model:null};
let scene,camera,renderer,controls,loader,modelRequestId=0;
const FILTER_NAMES={building:"مبنى",vehicle:"وحدة / مركبة",environment:"بيئة",army_unit:"وحدة Q4"};
function setLoading(visible,message){loadingMessage.textContent=message||"جارٍ تحميل النموذج...";loadingOverlay.classList.toggle("hidden",!visible)}
function showError(message){setLoading(true,message)}
function initScene(){
 scene=new THREE.Scene();scene.background=new THREE.Color(0x0b1422);
 camera=new THREE.PerspectiveCamera(38,1,0.01,1000);
 renderer=new THREE.WebGLRenderer({canvas,antialias:true,alpha:false,powerPreference:"low-power"});
 renderer.setPixelRatio(Math.min(window.devicePixelRatio||1,1.5));
 renderer.outputColorSpace=THREE.SRGBColorSpace;renderer.toneMapping=THREE.ACESFilmicToneMapping;renderer.toneMappingExposure=1.1;
 scene.add(new THREE.HemisphereLight(0xc8e3ff,0x182536,1.8));
 const key=new THREE.DirectionalLight(0xffffff,2.4);key.position.set(7,10,6);scene.add(key);
 const fill=new THREE.DirectionalLight(0x74c9d2,1);fill.position.set(-7,4,-5);scene.add(fill);
 const rim=new THREE.DirectionalLight(0x9bb7ff,.8);rim.position.set(2,5,-8);scene.add(rim);
 const grid=new THREE.GridHelper(48,48,0x30445b,0x1b2b3d);grid.position.y=-.025;grid.material.transparent=true;grid.material.opacity=.48;scene.add(grid);
 controls=new OrbitControls(camera,renderer.domElement);controls.enableDamping=true;controls.dampingFactor=.075;
 controls.enablePan=true;controls.rotateSpeed=.7;controls.zoomSpeed=.85;controls.minDistance=1;controls.maxDistance=120;controls.maxPolarAngle=Math.PI*.49;
 loader=new GLTFLoader();
 const resize=()=>{const w=Math.max(1,viewport.clientWidth),h=Math.max(1,viewport.clientHeight);renderer.setSize(w,h,false);camera.aspect=w/h;camera.updateProjectionMatrix()};
 if("ResizeObserver"in window)new ResizeObserver(resize).observe(viewport);else window.addEventListener("resize",resize);
 resize();renderer.setAnimationLoop(()=>{controls.update();renderer.render(scene,camera)});
}
function disposeModel(object){
 if(!object)return;
 object.traverse(node=>{if(!node.isMesh)return;if(node.geometry)node.geometry.dispose();
  const materials=Array.isArray(node.material)?node.material:[node.material];
  materials.forEach(material=>{if(!material)return;Object.values(material).forEach(v=>{if(v&&v.isTexture)v.dispose()});material.dispose()});
 });
 if(scene)scene.remove(object);
}
function categoryLabel(item){
 if(item.legacy)return "مبنى سابق محفوظ للمقارنة";
 if(item.type==="army_unit")return "وحدة خيالية · فصيل "+(item.army_label||item.army||"Q4");
 if(item.type==="building")return "مبنى";if(item.type==="vehicle")return "وحدة / مركبة";return "عنصر بيئي";
}
function subtitle(item){return item.type==="army_unit"?"Q4 · "+(item.army_label||item.army||"")+" · "+item.name:(FILTER_NAMES[item.type]||"عنصر")+" · "+item.name}
function renderList(){
 list.innerHTML="";
 const visible=state.items.filter(item=>{
  const typeOk=state.filter==="all"||item.type===state.filter;
  const text=[item.title,item.name,item.army,item.army_label,item.role_style].filter(Boolean).join(" ").toLowerCase();
  return typeOk&&(!state.query||text.includes(state.query));
 });
 countNode.textContent=String(visible.length);
 if(!visible.length){const e=document.createElement("div");e.className="loading-list";e.textContent="لا توجد عناصر مطابقة.";list.appendChild(e);return}
 visible.forEach(item=>{
  const button=document.createElement("button");button.type="button";button.className="asset-card"+(state.selected?.name===item.name?" active":"");
  const image=document.createElement("img");image.className="asset-thumb";image.src=item.preview;image.alt="";image.loading="lazy";
  const copy=document.createElement("span");copy.className="asset-card-copy";
  const title=document.createElement("span");title.className="asset-card-title";title.textContent=item.title||item.name;
  const sub=document.createElement("span");sub.className="asset-card-subtitle";sub.textContent=subtitle(item);
  const arrow=document.createElement("span");arrow.className="asset-card-arrow";arrow.textContent="‹";
  copy.append(title,sub);button.append(image,copy,arrow);button.addEventListener("click",()=>selectItem(item));list.appendChild(button);
 });
}
function frameModel(object){
 const bounds=new THREE.Box3().setFromObject(object),size=bounds.getSize(new THREE.Vector3()),center=bounds.getCenter(new THREE.Vector3());
 const span=Math.max(size.x,size.y,size.z,1);
 object.position.x-=center.x;object.position.z-=center.z;object.position.y-=bounds.min.y;
 controls.target.set(0,Math.max(size.y*.42,.25),0);camera.near=Math.max(span/1000,.01);camera.far=span*100;
 camera.position.set(span*1.45,Math.max(span*.92,.8),span*1.7);camera.updateProjectionMatrix();
 controls.minDistance=Math.max(span*.55,.5);controls.maxDistance=span*10;controls.update();
}
function selectItem(item){
 state.selected=item;const request=++modelRequestId;renderList();
 titleNode.textContent=item.title||item.name;categoryNode.textContent=categoryLabel(item);
 descriptionNode.textContent=item.description||"نموذج ثلاثي الأبعاد من مكتبة FRONTLINE.";
 filenameNode.textContent=item.name+".glb";setLoading(true,"جارٍ تحميل "+(item.title||item.name)+"...");
 if(state.model){disposeModel(state.model);state.model=null}
 loader.load(item.model,gltf=>{
  if(request!==modelRequestId){disposeModel(gltf.scene);return}
  state.model=gltf.scene;state.model.traverse(n=>{if(n.isMesh){n.castShadow=false;n.receiveShadow=false}});
  scene.add(state.model);frameModel(state.model);setLoading(false);
 },progress=>{
  if(request===modelRequestId&&progress.lengthComputable)setLoading(true,"جارٍ تحميل النموذج... "+Math.round(progress.loaded/progress.total*100)+"%");
 },error=>{if(request!==modelRequestId)return;console.error("Model load failed:",item.name,error);showError("تعذر تحميل هذا النموذج. جرّب عنصراً آخر.")});
}
function wireControls(){
 document.querySelectorAll(".filter").forEach(button=>button.addEventListener("click",()=>{
  document.querySelectorAll(".filter").forEach(n=>n.classList.remove("active"));button.classList.add("active");state.filter=button.dataset.filter;renderList();
 }));
 searchInput.addEventListener("input",()=>{state.query=searchInput.value.trim().toLowerCase();renderList()});
 document.getElementById("reset-camera").addEventListener("click",()=>{if(state.selected)selectItem(state.selected)});
}
async function start(){
 try{
  initScene();wireControls();const response=await fetch("data/catalog.json");if(!response.ok)throw new Error("Catalog request failed: "+response.status);
  const catalog=await response.json();state.items=Array.isArray(catalog.items)?catalog.items:[];
  if(catalog.item_count!==EXPECTED_ASSET_COUNT||state.items.length!==EXPECTED_ASSET_COUNT)throw new Error("Expected "+EXPECTED_ASSET_COUNT+" models, found "+state.items.length);
  const counts=state.items.reduce((all,item)=>{all[item.type]=(all[item.type]||0)+1;return all},{});
  Object.keys(EXPECTED_TYPES).forEach(type=>{if(counts[type]!==EXPECTED_TYPES[type])throw new Error("Catalog category mismatch for "+type)});
  totalNode.textContent=state.items.length+" نموذجاً ثلاثي الأبعاد";renderList();if(state.items.length)selectItem(state.items[0]);
 }catch(error){console.error(error);showError("تعذر فتح مكتبة النماذج. أعد تثبيت نسخة المعاينة.")}
}
start();