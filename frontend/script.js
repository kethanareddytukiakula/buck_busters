(function initSpace(){
  const canvas = document.getElementById('spaceCanvas');
  if (!canvas) return;
  const ctx = canvas.getContext('2d');
  const app = canvas.closest('.app');
  let w, h, dpr;
  
  function resize(){
    dpr = window.devicePixelRatio || 1;
    const rect = app.getBoundingClientRect();
    w = canvas.width = Math.floor(rect.width * dpr);
    h = canvas.height = Math.floor(rect.height * dpr);
    canvas.style.width = rect.width + 'px';
    canvas.style.height = rect.height + 'px';
    ctx.setTransform(dpr,0,0,dpr,0,0);
  }
  
  const resizeObs = new ResizeObserver(() => {
    ctx.setTransform(1,0,0,1,0,0);
    resize();
  });
  resizeObs.observe(app);

  const stars = [];
  const meteors = [];
  const ships = [];
  let STAR_COUNT = Math.floor((window.innerWidth*window.innerHeight)/12000);

  function rand(min, max){ return Math.random()*(max-min)+min; }

  function makeStars(){
    stars.length=0;
    if (!app) return;
    const rect = app.getBoundingClientRect();
    STAR_COUNT = Math.max(30, Math.floor((rect.width*rect.height)/12000));
    for(let i=0;i<STAR_COUNT;i++){
      stars.push({x:rand(0,rect.width), y:rand(0,rect.height), r:rand(0.3,1.2), a:rand(0.2,1), tw:rand(0.003,0.018)});
    }
  }

  function spawnMeteor(){
    if (!app) return;
    const rect = app.getBoundingClientRect();
    meteors.push({
      x: rand(rect.width*0.6, rect.width+100),
      y: rand(-100, 0),
      vx: -rand(3,8),
      vy: rand(2,6),
      life: rand(400,700),
      len: rand(50,120),
      h: rect.height
    });
  }

  function spawnShip(){
    if (!app) return;
    const rect = app.getBoundingClientRect();
    const dir = Math.random() > 0.5 ? 1 : -1;
    ships.push({
      x: dir===1 ? -40 : rect.width+40,
      y: rand(40, rect.height*0.6),
      vx: dir*rand(0.4,1.2),
      bob: rand(8,28),
      angle: rand(0,Math.PI*2),
      dir,
      h: rect.height
    });
  }

  let tick = 0;
  function update(){
    tick++;
    for(const s of stars){
      s.a += (Math.sin(tick*s.tw)*0.004);
      if (s.a>1) s.a=1;
      if (s.a<0.15) s.a=0.15;
    }

    for(let i=meteors.length-1;i>=0;i--){
      const m = meteors[i];
      m.x += m.vx;
      m.y += m.vy;
      m.life -= 1;
      if (!app) break;
      const rect = app.getBoundingClientRect();
      if (m.life<=0 || m.x< -100 || m.y > rect.height+100) meteors.splice(i,1);
    }

    for(let i=ships.length-1;i>=0;i--){
      const s = ships[i];
      s.x += s.vx;
      s.angle += 0.015;
      s.y += Math.sin(s.angle)*0.25;
      if (!app) break;
      const rect = app.getBoundingClientRect();
      if ((s.dir===1 && s.x>rect.width+100) || (s.dir===-1 && s.x<-100)) ships.splice(i,1);
    }

    if (Math.random()<0.008) spawnMeteor();
    if (Math.random()<0.004) spawnShip();
  }

  function draw(){
    if (!app) return;
    const rect = app.getBoundingClientRect();
    ctx.clearRect(0,0,rect.width,rect.height);
    ctx.save();
    
    const g = ctx.createLinearGradient(0,0,rect.width,rect.height);
    g.addColorStop(0, 'rgba(5,20,50,0.25)');
    g.addColorStop(1, 'rgba(0,20,40,0.35)');
    ctx.fillStyle = g;
    ctx.fillRect(0,0,rect.width,rect.height);

    for(const s of stars){
      ctx.beginPath();
      ctx.fillStyle = `rgba(150,200,255,${s.a})`;
      ctx.arc(s.x, s.y, s.r, 0, Math.PI*2);
      ctx.fill();
    }

    for(const m of meteors){
      const grad = ctx.createLinearGradient(m.x, m.y, m.x - m.vx*3, m.y - m.vy*3);
      grad.addColorStop(0, 'rgba(100,200,255,0.9)');
      grad.addColorStop(1, 'rgba(0,150,255,0.0)');
      ctx.strokeStyle = grad;
      ctx.lineWidth = 1.5;
      ctx.beginPath();
      ctx.moveTo(m.x, m.y);
      ctx.lineTo(m.x - m.vx*m.len*0.08, m.y - m.vy*m.len*0.08);
      ctx.stroke();

      ctx.beginPath();
      ctx.fillStyle = 'rgba(150,220,255,0.95)';
      ctx.arc(m.x, m.y, 1.8,0,Math.PI*2);
      ctx.fill();
    }

    for(const s of ships){
      ctx.save();
      ctx.translate(s.x, s.y);
      ctx.rotate(s.vx*0.12);
      
      ctx.beginPath();
      ctx.fillStyle = 'rgba(0,150,255,0.1)';
      ctx.ellipse(-8,4,14,5,Math.PI/6,0,Math.PI*2);
      ctx.fill();
      
      ctx.beginPath();
      ctx.fillStyle = '#00D4FF';
      ctx.moveTo(10,0);
      ctx.lineTo(-8,-6);
      ctx.lineTo(-8,6);
      ctx.closePath();
      ctx.fill();
      
      ctx.beginPath();
      ctx.fillStyle = 'rgba(0,100,200,0.8)';
      ctx.arc(-1,0,2.5,0,Math.PI*2);
      ctx.fill();
      
      ctx.restore();
    }

    ctx.restore();
  }

  function loop(){
    update();
    draw();
    requestAnimationFrame(loop);
  }

  resize();
  makeStars();
  loop();
  
  window.addEventListener('resize', ()=>{ makeStars(); resize(); });

})();

const messagesEl = document.getElementById("messages");
const form = document.getElementById("chatForm");
const promptInput = document.getElementById("prompt");

// Chat functions
function appendMessage(role, text) {
    const wrap = document.createElement("div");
    wrap.className = `msg ${role}`;

    const bubble = document.createElement("div");
    bubble.className = "bubble";
    bubble.innerText = text;

    wrap.appendChild(bubble);
    messagesEl.appendChild(wrap);
    messagesEl.scrollTop = messagesEl.scrollHeight;
}

function setTyping(on) {
    let el = document.querySelector(".typing");
    if (on) {
        if (!el) {
            el = document.createElement("div");
            el.className = "msg bot typing";
            el.innerHTML = '<div class="bubble">●●●</div>';
            messagesEl.appendChild(el);
            messagesEl.scrollTop = messagesEl.scrollHeight;
        }
    } else {
        if (el) el.remove();
    }
}

async function askBackend(question) {
    setTyping(true);
    try {
        const res = await fetch("http://127.0.0.1:8000/ask", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ question })
        });

        if (!res.ok) throw new Error("Network error");
        const data = await res.json();
        return data.answer || "No answer found.";
    } catch (err) {
        console.error(err);
        return "Sorry, something went wrong.";
    } finally {
        setTyping(false);
    }
}

form.addEventListener("submit", async (e) => {
    e.preventDefault();

    const question = promptInput.value.trim();
    if (!question) return;

    appendMessage("user", question);
    promptInput.value = "";

    const answer = await askBackend(question);
    appendMessage("bot", answer);
});

// Ctrl + Enter shortcut
promptInput.addEventListener("keydown", (e) => {
    if (e.key === "Enter" && (e.ctrlKey || e.metaKey)) {
        form.requestSubmit();
    }
});

// Welcome message
appendMessage("bot", "Hello! I can search the uploaded PDFs. Ask me anything.");
