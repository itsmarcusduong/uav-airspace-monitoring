// W13 muc B (#217): quay video dashboard tu dong bang Playwright tren ban sao bundle run24 (w13_replay_bundle.py).
// Chay: python scripts/pipeline/api.py --bundle <ban sao bundle> (cong 8000), roi: node scripts/demo/record_dashboard_w13.js
// Video webm ghi vao ./vid, ma hoa lai H.264 bang ffmpeg (libx264 veryfast crf 23). Ket qua: Drive demo/W13 E1_W13_dashboard_demo.mp4.
const { chromium } = require('playwright');
const W = 1280, H = 900;
(async () => {
  const b = await chromium.launch();
  const ctx = await b.newContext({ viewport: { width: W, height: H }, recordVideo: { dir: 'vid', size: { width: W, height: H } } });
  const p = await ctx.newPage();
  const cap = async (t, ms) => {
    await p.evaluate((t) => {
      let d = document.getElementById('demo-cap');
      if (!d) { d = document.createElement('div'); d.id = 'demo-cap';
        Object.assign(d.style, { position: 'fixed', right: '16px', bottom: '16px', width: '330px', padding: '12px 14px', background: 'rgba(20,20,20,.86)',
          color: '#fff', font: '15px/1.45 system-ui, sans-serif', borderRadius: '8px', zIndex: 99999, whiteSpace: 'pre-line' }); document.body.appendChild(d); }
      d.textContent = t; }, t);
    if (ms) await p.waitForTimeout(ms);
  };
  const playSrc = async (src, t, ms) => {
    await cap(t); await p.selectOption('#source', src); await p.waitForTimeout(1500);
    await p.click('#play'); await p.waitForTimeout(ms);
  };
  await p.goto('http://127.0.0.1:8000/'); await p.waitForTimeout(1500);
  await cap('E1 · Dashboard phát lại (W13)\nRun 24 = hệ thống cuối đã khóa ở W11 (YOLO11n + ByteTrack-e1 + ROI center_hex + luật R1) trên tập test.\n4 video chọn theo luật đặt trước (W13_W14_PLAN mục A).', 9000);
  await playSrc('V_DRONE_093', 'Luật 1 · V_DRONE_093 (Drone)\nCảnh báo R1 "xuất hiện trong vùng" dài nhất trên test.\nKhung đỏ: track ID 1, lớp Drone.', 13000);
  await cap('Người vận hành xác nhận cảnh báo đúng.\n(Định danh review cục bộ, chưa xác thực.)');
  await p.click('#reviewer'); await p.keyboard.type('quang', { delay: 120 }); await p.waitForTimeout(800);
  await p.click('#events button[data-action="confirmed"]'); await p.waitForTimeout(6000);
  await playSrc('V_AIRPLANE_035', 'Luật 4 · V_AIRPLANE_035 (Airplane) · CA LỖI\nDetector gán lớp Drone cho chính chiếc máy bay (track 8, track 9), nên R1 cảnh báo sai 2 lần.', 12000);
  await cap('Người vận hành đánh dấu cả hai cảnh báo là "Báo sai".');
  for (const k of [0, 1]) { await p.locator('#events button[data-action="false_alarm"]').nth(k).click(); await p.waitForTimeout(1800); }
  await p.waitForTimeout(6000);
  await playSrc('V_AIRPLANE_020', 'Luật 2 · V_AIRPLANE_020 (Airplane)\nLuật R0 (chỉ detector, không hiện trên dashboard) cảnh báo sai gần suốt video; R1 (track + xác nhận + đa số lớp Drone) không cảnh báo.', 12500);
  await playSrc('V_DRONE_054', 'Luật 3 · V_DRONE_054 (Drone) · ca khó\nTrack recall thấp nhất trong 11 video Drone được chấm ở run 24; R1 vẫn cảnh báo.', 12500);
  await cap('Lọc lại theo nguồn: review đã lưu (trạng thái false_alarm), có thể kiểm tra lại.\nSố liệu: results/W10/kaggle_run_24, results/W13/kaggle_run_30.'); await p.selectOption('#source', 'V_AIRPLANE_035'); await p.waitForTimeout(9000);
  await cap('V_DRONE_093: cảnh báo đã được xác nhận (confirmed). Phát lại ở tốc độ 2.'); await p.selectOption('#source', 'V_DRONE_093'); await p.waitForTimeout(2500);
  await p.selectOption('#speed', '2'); await p.click('#play'); await p.waitForTimeout(8000);
  await cap('Hết demo. Video overlay của 4 video: Drive demo/W13.', 5000);
  await p.close(); await ctx.close(); await b.close();
})();
