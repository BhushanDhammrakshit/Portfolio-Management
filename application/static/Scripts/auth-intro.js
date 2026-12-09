function showLoginIntro() {
  return new Promise((resolve) => {
    const overlay = document.createElement('div');
    overlay.id = 'login-intro-overlay';
    overlay.style.cssText = `
      position: fixed; inset: 0; z-index: 9999;
      background: #0e2248; display: flex;
      align-items: center; justify-content: center;
      transition: opacity 0.4s ease;
    `;

    overlay.innerHTML = `
      <style>
        :root {
          --navy: #0e2248;
          --navy2: #112a57;
          --teal: #1fae7f;
          --white: #ffffff;
          color-scheme: dark;
        }
        * { box-sizing: border-box; margin: 0; padding: 0; }
        html, body {
          height: 100%;
          background: var(--navy);
          overflow: hidden;
        }
        body {
          display: flex;
          align-items: center;
          justify-content: center;
          font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Arial, sans-serif;
        }
        .stage {
          position: relative;
          display: flex;
          align-items: center;
          gap: 22px;
        }
        .icon-wrap {
          width: 130px;
          height: 130px;
          position: relative;
        }
        .bg-square {
          position: absolute;
          inset: 0;
          border-radius: 28px;
          background: linear-gradient(145deg, var(--navy2), var(--navy));
          opacity: 0;
          transform: scale(0.3) rotate(-25deg);
          animation: bg-in 0.55s cubic-bezier(0.22, 1, 0.36, 1) 0s forwards;
          box-shadow: 0 10px 40px rgba(0,0,0,0.35);
        }
        svg.icon-svg {
          position: absolute;
          inset: 0;
          width: 100%;
          height: 100%;
        }
        .part {
          opacity: 0;
          fill: none;
        }
        .ring {
          stroke: var(--white);
          stroke-width: 14;
          stroke-linecap: round;
          transform: scale(0.5) rotate(-130deg);
          transform-origin: 100px 100px;
          animation: ring-in 0.65s cubic-bezier(0.17, 0.84, 0.44, 1) 0.3s forwards;
        }
        .wick {
          stroke: var(--teal);
          stroke-width: 8;
          stroke-linecap: round;
          transform: translateY(-140px) scaleY(0.4);
          transform-origin: 100px 100px;
          animation: wick-in 0.5s cubic-bezier(0.17, 0.84, 0.44, 1) 0.6s forwards;
        }
        .candle-body {
          fill: var(--teal);
          opacity: 0;
          transform: translateY(140px) scaleY(0.2);
          transform-origin: 100px 115px;
          animation: body-in 0.5s cubic-bezier(0.17, 0.84, 0.44, 1) 0.68s forwards;
        }
        .flash {
          position: absolute;
          inset: 0;
          border-radius: 28px;
          background: var(--white);
          opacity: 0;
          animation: flash-pulse 0.4s ease-out 0.95s forwards;
          pointer-events: none;
        }
        @keyframes bg-in {
          0%   { opacity: 0; transform: scale(0.3) rotate(-25deg); }
          70%  { opacity: 1; transform: scale(1.06) rotate(3deg); }
          100% { opacity: 1; transform: scale(1) rotate(0deg); }
        }
        @keyframes ring-in {
          0%   { opacity: 0; transform: scale(0.5) rotate(-130deg); }
          20%  { opacity: 1; }
          70%  { transform: scale(1.04) rotate(4deg); }
          100% { opacity: 1; transform: scale(1) rotate(0deg); }
        }
        @keyframes wick-in {
          0%   { opacity: 0; transform: translateY(-140px) scaleY(0.4); }
          30%  { opacity: 1; }
          100% { opacity: 1; transform: translateY(0) scaleY(1); }
        }
        @keyframes body-in {
          0%   { opacity: 0; transform: translateY(140px) scaleY(0.2); }
          30%  { opacity: 1; }
          100% { opacity: 1; transform: translateY(0) scaleY(1); }
        }
        @keyframes flash-pulse {
          0%   { opacity: 0.55; }
          100% { opacity: 0; }
        }
        .wordmark {
          display: flex;
          font-weight: 700;
          font-size: 40px;
          letter-spacing: -0.5px;
          white-space: nowrap;
        }
        .wordmark .finance { color: #c9d3e6; font-weight: 500; }
        .wordmark .candle { color: var(--white); }
        .letter {
          display: inline-block;
          opacity: 0;
          transform: translateX(18px);
          animation: letter-in 0.35s ease-out forwards;
        }
        @keyframes letter-in {
          0%   { opacity: 0; transform: translateX(18px); }
          100% { opacity: 1; transform: translateX(0); }
        }
        @media (max-width: 560px) {
          .stage { flex-direction: column; gap: 18px; }
          .icon-wrap { width: 100px; height: 100px; }
          .wordmark { font-size: clamp(30px, 9vw, 40px); }
        }
      </style>
      <div class="stage">
        <div class="icon-wrap">
          <div class="bg-square"></div>
          <svg class="icon-svg" viewBox="0 0 200 200">
            <path class="part ring" d="M 148.86 138.17 A 62 62 0 1 1 148.86 61.83"></path>
            <line class="part wick" x1="100" y1="38" x2="100" y2="190"></line>
            <rect class="part candle-body" x="85" y="70" width="30" height="90" rx="5"></rect>
          </svg>
          <div class="flash"></div>
        </div>
        <div class="wordmark" id="wordmark"></div>
      </div>
    `;

    document.body.appendChild(overlay);

    const text = "financeCandle";
    const splitAt = 7;
    const wm = overlay.querySelector('#wordmark');
    const baseDelay = 0.95;
    const step = 0.045;
    [...text].forEach((ch, i) => {
      const span = document.createElement('span');
      span.className = 'letter ' + (i < splitAt ? 'finance' : 'candle');
      span.textContent = ch;
      span.style.animationDelay = (baseDelay + i * step) + 's';
      wm.appendChild(span);
    });

    setTimeout(() => {
      overlay.style.opacity = '0';
      setTimeout(() => {
        overlay.remove();
        resolve();
      }, 400);
    }, 1800);
  });
}

window.showLoginIntro = showLoginIntro;
