# 雙人擺姿室 Pose Studio

給插畫、漫畫與分鏡創作者使用的雙人偶擺姿工具。單一個 HTML 檔，用瀏覽器直接打開即可，**不需要訂閱、不需要登入、不需要網路**。

## 怎麼用

用 Chrome 或 Edge 打開 `pose-studio.html`（可以直接雙擊，走 `file://`）。

1. 用文字想好場景後，在這裡擺兩位人偶（A 較高大、B 較纖細）。
2. 左邊點選關節，右邊用滑桿調整角度、體型、手指、面容。
3. 「鏡位」分頁可改鏡頭，並選擇匯出尺寸。畫面中的金色取景框就是最終出圖範圍，框外會變暗。
4. 按「人物入框」會自動拉遠或拉近，把頭、手、腳留在框內。
5. 按「匯出參考圖」可預覽並下載乾淨 PNG（不含選取圈、操作環與地格）。

場景會自動保存在這個瀏覽器裡。也可用「姿勢 JSON」匯出／匯入備份。

## 匯出尺寸（預設為電子書 5:7）

| 預設 | 尺寸 | 用途 |
| --- | --- | --- |
| 電子書內頁（預設） | 1400 × 1960 | Kobo／讀墨內頁 |
| 高解析 | 2800 × 3920 | 同樣 5:7，印刷或放大 |
| 作者橫幅 | 2048 × 1152 | 作者頁橫幅 |
| 原版 | 2770 × 1792 | 舊版橫式參考圖 |
| 自訂 | 任意寬 × 高 | 其他需求 |

取景框可顯示約 5% 的安全虛線。匯出的 PNG 只含框內畫面。

## 內建場景

- **雙人餵粥**：兩人對坐，A 拿碗與匙靠近 B。
- **站立起點**：兩人自然站立，方便從頭擺姿勢。

舞台地面比人偶大很多，可以先擺動作、再取景。

## 給腳本用的 API（`window.poseAPI`）

在瀏覽器主控台或無頭瀏覽器裡可直接呼叫：

```js
poseAPI.setJoint('A', 'rShoulder', -80, 0, 16);
poseAPI.setFigure('A', -0.4, 0.44, 0, 70);
poseAPI.setBody('B', { height: 165, muscle: 0.2 });
poseAPI.setFingers('A', 'R', { curl: { index: 40 } });
poseAPI.setCamera({ orbit: 30, pitch: 10, distance: 3.5, fov: 36 });
poseAPI.setExport('ebook');          // 或 setExport(1400, 1960)
poseAPI.loadPreset('雙人餵粥');      // 或 '站立起點' / 'feed' / 'stand'
poseAPI.zoomToFit(0.10);
const scene = poseAPI.getScene();    // 存成 JSON
poseAPI.loadScene(scene);
const dataUrl = await poseAPI.exportPNG();
```

其他方法：`setFace`、`addProp`。

## 無頭出圖 `render.py`

用來批次把場景 JSON 或內建預設渲成 PNG。需要 Python 3 與 Playwright（含 Chromium），並用 SwiftShader 軟體做 WebGL。

```bash
python render.py --scene-preset 雙人餵粥 out.png --size 1400x1960 --zoom-fit
python render.py --scene-preset 站立起點 out.png --preset ebook
python render.py scene.json out.png --preset hires
python render.py scene.json out.png --size 2048x1152
```

若此資料夾裡有 `.venv`，`render.py` 會自動改用裡面的 Python。在 Windows 上若要跑無頭出圖，需自行安裝：

```bash
python -m venv .venv
.venv\Scripts\pip install playwright
.venv\Scripts\playwright install chromium
```

一般擺姿與匯出直接打開 HTML 即可，不必裝 Python。

## 操作備註

- 拖曳空白處旋轉鏡頭、右鍵平移、滾輪縮放。
- 點人偶上的關節，會出現金色圈。
- 「顯示旋轉操作環」可在 3D 裡直接轉關節。
- Ctrl+Z／Ctrl+Y 復原與重做。
- 道具可綁到 A／B 的左、右手，並可匯入本地 GLB。
- 「白底」會把背景與地面改成白色，方便後製。

## 第三方元件

內嵌 Three.js r187（MIT）；授權全文見 THIRD_PARTY_NOTICES.txt。
