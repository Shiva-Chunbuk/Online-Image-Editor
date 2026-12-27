const paths = {
  adjust: "M3 6h4m4 0h10M3 12h10m4 0h4M3 18h4m4 0h10M7 4h4v4H7zM13 10h4v4h-4zM7 16h4v4H7z",
  crop: "M6 2v14a2 2 0 002 2h14M2 6h14a2 2 0 012 2v14",
  resize: "M9 3H3v6M3 3l7 7m5 11h6v-6m0 6-7-7M15 3h6v6M3 15v6h6",
  smart: "M12 3c1 7 2 8 9 9-7 1-8 2-9 9-1-7-2-8-9-9 7-1 8-2 9-9Zm7-2v5m-2.5-2.5h5M5 17v5m-2.5-2.5h5",
  erase: "M3 15a2 2 0 010-3l9-9a2 2 0 013 0l6 6a2 2 0 010 3l-9 9H9zm4-7 9 9m-4 4h10",
  batch: "m12 3 10 5-10 5L2 8zM2 12l10 5 10-5M2 16l10 5 10-5",
  samples: "M5 3h14q2 0 2 2v14q0 2-2 2H5q-2 0-2-2V5q0-2 2-2ZM3 17l5-6 4 4 3-3 6 6M17 8a1.5 1.5 0 1 1-3 0 1.5 1.5 0 1 1 3 0Z",
  undo: "M9 5 3 11l6 6M3 11h11q7 0 7 8", redo: "m15 5 6 6-6 6M21 11H10q-7 0-7 8",
  open: "M12 15V3M7 8l5-5 5 5M3 14v5q0 2 2 2h14q2 0 2-2v-5",
  download: "M12 3v12m-5-5 5 5 5-5M3 15v4q0 2 2 2h14q2 0 2-2v-4",
  reset: "M3 4v6h6M3 10a9 9 0 1 1 1 7", compare:"M9 4H4v16h5M15 4h5v16h-5M12 2v20",
  split:"m8 8-4 4 4 4m8-8 4 4-4 4", minus:"M5 12h14", plus:"M5 12h14M12 5v14",
  fit:"M3 8V3h5m8 0h5v5m0 8v5h-5m-8 0H3v-5M8 9h8v6H8z",
  full:"M9 4H4v5m11-5h5v5m0 6v5h-5m-6 0H4v-5",
  close:"M5 5l14 14M5 19 19 5", check:"m4 12 5 5L20 6",
  brightness:"M17 12a5 5 0 1 1-10 0 5 5 0 1 1 10 0ZM12 2v2m0 16v2M2 12h2m16 0h2M5 5l1.5 1.5m11 11L19 19m0-14-1.5 1.5m-11 11L5 19",
  contrast:"M21 12a9 9 0 1 1-18 0 9 9 0 1 1 18 0ZM12 3v18m3-16v14m3-12v10",
  saturation:"M12 3C10 7 5 10 5 15a7 7 0 1 0 14 0c0-5-5-8-7-12Zm-3 12q0 3 3 3",
  warmth:"M9 13V5a3 3 0 0 1 6 0v8a5 5 0 1 1-6 0ZM12 9v9m6-14h2m-2 4h2",
  sharpness:"m12 3 10 17H2ZM12 4v16", vignette:"M3 12a9 9 0 1 0 18 0 9 9 0 1 0-18 0Zm5 0a4 4 0 1 0 8 0 4 4 0 1 0-8 0Z",
  blur:"M12 3h.1m0 18H12M7 6h.1m10 0h.1M3 12h.1M21 12h.1M7 18h.1m10 0h.1M8 12h.1M16 12h.1M12 8h.1M12 16h.1M12 12h.1",
  faces:"M3 9V4h5m8 0h5v5m0 6v5h-5m-8 0H3v-5M9 10v1m6-1v1m-6 3q3 3 6 0",
  cutout:"M4 8V4h4m8 0h4v4m0 8v4h-4m-8 0H4v-4M8 12a4 4 0 1 0 8 0 4 4 0 1 0-8 0ZM4 12h.1M12 4h.1M20 12h.1M12 20h.1",
  flip:"M12 2v20M9 5 2 19h7ZM15 5l7 14h-7Z", rotate:"M21 4v6h-6m6 0a9 9 0 1 0-1 7"
}
const icon = key => '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="' + paths[key] + '"/></svg>'
const title = s => s[0].toUpperCase() + s.slice(1)
const tools = {adjust:"Adjust", crop:"Crop", resize:"Resize", smart:"Smart", erase:"Erase", batch:"Batch", samples:"Samples"}
const names = {adjust:"Adjustments", crop:"Crop & rotate", smart:"Smart tools", erase:"Object eraser", batch:"Batch editor"}
const sliders = ["brightness","contrast","saturation","warmth","sharpness","vignette","blur"]
const formats = {jpg:"JPEG", png:"PNG", webp:"WebP"}
const options = choices => Object.entries(choices).map(([k,v]) => '<option value="'+ k +'">'+ v +'</option>').join("")
const button = (key, label, symbol, style="outline") =>
  `<button id="${key}" class="${style}">${symbol ? icon(symbol) : ""}${label}</button>`
const slider = (id, value=0, min=0, label=title(id)) =>
  `<label class="range"><span>${paths[id] ? icon(id) : ""}${label}<output></output></span>
  <input id="${id}" type="range" min="${min}" max="100" value="${value}"></label>`

function mount(root) {
  const $ = selector => root.querySelector(selector)
  const all = selector => [...root.querySelectorAll(selector)]
  const click = (id, fn) => { $("#"+id).onclick = fn }
  const viewport = $("#viewport"), frame = $("#frame"), photo = $("#photo"), brush = $("#brush")
  const panel = $("#options"), dialog = $("#dialog-body")
  let current, tool, preset = "original", zoom, split = 50, crop, batch = []
  let serial = 0, active, queued, timer, notice

  all("[data-icon]").forEach(el => el.innerHTML = icon(el.dataset.icon) + el.innerHTML)
  $("nav").innerHTML = Object.entries(tools).map(([k,v]) => button(k+"Tab",v,k,"tool")).join("")
  for (const key of Object.keys(tools)) click(key+"Tab", () => key === "samples" ? samples() : select(key))

  function toast(message) {
    clearTimeout(notice)
    $("#toast").textContent = message
    $("#toast").hidden = false
    notice = setTimeout(() => $("#toast").hidden = true, 4200)
  }

  function request(action, values={}, done) {
    clearTimeout(timer)
    const job = {action, values, done}
    if (active) {
      if (active.action === "preview") queued = job
      return
    }
    active = job
    if (action !== "preview") {
      $("#toast").hidden = true
      $("#busy").hidden = false
    }
    root.send("request", {action, id:++serial, ...values})
  }

  function receive(data) {
    if (!data || (current && (!active || data.id !== serial))) return
    const job = active
    active = null
    $("#busy").hidden = true
    if (data.error) toast(data.error)
    else if (data.preview) {
      if (tool === "adjust" && dirty() && !queued) photo.src = data.preview
    } else if (data.file) job?.done(data.file)
    else if (data.image) {
      const fit = !current || data.opened || String(data.size) !== String(current.size)
      if (data.opened || !current) {
        $("#before").src = data.image
        $("#comparison").hidden = true
        $("#compare").classList.remove("active")
      }
      current = data
      photo.src = data.image
      $("#filename").textContent = data.name
      $("#dimensions").textContent = data.size.join(" × ")+" px"
      $("#reset").disabled = !data.edited
      if (fit) setZoom()
      renderPresets()
      select(data.opened ? "adjust" : tool, true)
      if (job?.action === "faces") toast("Check all faces before sharing.")
      job?.done?.()
    }
    if (queued) {
      const next = queued
      queued = null
      request(next.action, next.values, next.done)
    }
  }

  function renderPresets() {
    $("#presets").replaceChildren()
    for (const [key, src] of Object.entries(current.looks)) {
      const el = document.createElement("button")
      el.innerHTML = '<img alt=""><span>' + (key === "mono" ? "B&W" : title(key)) + "</span>"
      el.firstChild.src = src
      el.dataset.look = key
      el.onclick = () => {
        if (tool !== "adjust") select("adjust")
        preset = key
        $("#intensity").closest("label").hidden = key === "original"
        all("[data-look]").forEach(b => b.classList.toggle("active", b === el))
        preview()
      }
      $("#presets").append(el)
    }
  }

  function updateRange(el) {
    const min = Number(el.min), value = Number(el.value)
    el.parentNode.querySelector("output").textContent = min < 0 && value > 0 ? "+"+value : value
    const zero = min < 0 ? 50 : 0, pos = (value-min)*100/(100-min)
    el.style.setProperty("--start", Math.min(zero,pos)+"%")
    el.style.setProperty("--end", Math.max(zero,pos)+"%")
  }
  function ranges(parent, changed) {
    for (const el of parent.querySelectorAll("input[type=range]")) {
      updateRange(el)
      el.oninput = () => { updateRange(el); changed?.() }
      el.ondblclick = () => { el.value = el.defaultValue; el.oninput() }
    }
  }
  const values = () => Object.fromEntries(sliders.map(k => [k, +$("#"+k).value]))
  const adjustments = () => ({preset, intensity:+$("#intensity").value, values:values()})
  const dirty = () => tool === "adjust" && ((preset !== "original" && +$("#intensity").value > 0) || Object.values(values()).some(Boolean))

  function preview() {
    clearTimeout(timer)
    $("#undo").disabled = !dirty() && !current.undo
    $("#redo").disabled = dirty() || !current.redo
    $("#apply").disabled = !dirty()
    if (!dirty()) photo.src = current.image
    else timer = setTimeout(() => request("preview", adjustments()), 95)
  }
  function commitFirst(fn) {
    if (dirty()) request("adjust", adjustments(), fn)
    else fn()
  }
  function select(key, force=false) {
    if (!force && key === tool) return
    if (!force && dirty()) return commitFirst(() => select(key))
    clearTimeout(timer)
    tool = key
    preset = "original"
    photo.src = current.image
    $("#undo").disabled = !current.undo
    $("#redo").disabled = !current.redo
    all(".tool").forEach(el => el.classList.toggle("active", el.id === key+"Tab"))
    all("[data-look]").forEach(b => b.classList.toggle("active", b.dataset.look === preset))
    $("aside h2").textContent = names[key] || tools[key]
    $("#clear").hidden = key === "smart"
    $("#crop").hidden = key !== "crop"
    brush.hidden = key !== "erase"
    if (!brush.hidden || !$("#crop").hidden) compare(false)
    $("#compare").disabled = key === "crop" || key === "erase"
    $(".footer").hidden = key === "smart"
    $("#apply").disabled = false
    $("#apply").innerHTML = icon("check") + ({adjust:"Apply edits", crop:"Apply crop", resize:"Resize image", erase:"Remove selection", batch:"Download ZIP"}[key] || "")
    panel.scrollTop = 0
    if (key === "adjust") {
      panel.innerHTML = button("auto","Auto enhance","smart","enhance") + slider("intensity",100) +
        sliders.map((s,i) => slider(s,0,i<4 ? -100 : 0)).join("")
      $("#intensity").parentNode.hidden = true
      ranges(panel, preview)
      click("auto", () => commitFirst(() => request("enhance")))
      click("apply", () => request("adjust", adjustments()))
      $("#apply").disabled = true
    }
    if (key === "smart") smart()
    if (key === "resize") resize()
    if (key === "crop") cropTools()
    if (key === "erase") erase()
    if (key === "batch") batchTools()
  }

  function smart() {
    panel.innerHTML = `<h3>Subject</h3>${button("cutout","Remove background","cutout")}${button("mask","Isolate subject mask","contrast")}
      <p>Works best with one clear subject. Use PNG or WebP for transparency.</p>
      <h3>Privacy</h3>${slider("strength",80,10,"Blur strength")}${button("faces","Blur faces","faces")}
      <h3>Super resolution</h3><div class="row">${button("twice","2×","resize")}${button("four","4×","resize")}</div>
      <p>Use a photo up to 4 MP for 2× or 1 MP for 4×. Resize larger photos first.</p>`
    ranges(panel)
    click("faces", () => request("faces", {strength:+$("#strength").value}))
    for (const name of ["cutout","mask"]) click(name, () => request(name))
    for (const [key,factor] of [["twice",2],["four",4]]) {
      const [w,h] = current.size
      $("#"+key).disabled = w*h*factor*factor > 16000000 || Math.max(w,h)*factor > 16383
      $("#"+key).title = (w*factor)+" × "+(h*factor)+" px"
      click(key, () => request("upscale",{factor}))
    }
  }

  function resize() {
    const [w,h] = current.size
    panel.innerHTML = `<label>Width (px)<input type="number" id="width" min="1" value="${w}"></label>
      <label>Height (px)<input type="number" id="height" min="1" value="${h}"></label>
      <label class="check"><input type="checkbox" id="ratio" checked>Lock aspect ratio</label>
      <h3>Scale</h3><div class="row">${[25,50,75].map(n=>button("scale"+n,n+"%")).join("")}</div>
      <p>For more detail when enlarging, try Super resolution in Smart.</p>`
    const width = $("#width"), height = $("#height")
    width.oninput = $("#ratio").onchange = () => { if ($("#ratio").checked) height.value = Math.max(1,Math.round(width.value*h/w)) }
    height.oninput = () => { if ($("#ratio").checked) width.value = Math.max(1,Math.round(height.value*w/h)) }
    for (const n of [25,50,75]) click("scale"+n, () => {
      width.value = Math.max(1,Math.round(w*n/100))
      height.value = Math.max(1,Math.round(h*n/100))
    })
    click("apply", () => request("resize", {width:+width.value,height:+height.value}))
  }

  function cropTools() {
    panel.innerHTML = `<label>Aspect ratio<select id="aspect">${["Free","1:1","4:3","3:2","16:9","9:16"].map(n=>"<option>"+n+"</option>").join("")}</select></label>
      <p>Drag the corners to resize. Drag inside to move the crop.</p><strong id="area"></strong>
      <h3>Rotate</h3><div class="row">${button("left","Left","reset")}${button("right","Right","rotate")}</div>
      <h3>Flip</h3><div class="row">${button("horizontal","Horizontal","flip")}${button("vertical","Vertical","flip")}</div>`
    for (const id of ["left","right"]) click(id, () => request("rotate", {right:id==="right"}))
    for (const id of ["horizontal","vertical"]) click(id, () => request("flip", {horizontal:id==="horizontal"}))
    const ratio = () => {
      const [x,y] = $("#aspect").value.split(":")
      return x/y * current.size[1]/current.size[0]
    }
    function draw(box) {
      crop = box
      const [x,y,r,b] = box
      Object.assign($("#selection").style,{left:x*100+"%",top:y*100+"%",width:(r-x)*100+"%",height:(b-y)*100+"%"})
      $("#area").textContent = Math.round((r-x)*current.size[0])+" × "+Math.round((b-y)*current.size[1])+" px"
    }
    $("#aspect").onchange = () => {
      const k = ratio() || 1, w = .9*Math.min(k,1), h = w/k
      draw([(1-w)/2,(1-h)/2,(1+w)/2,(1+h)/2])
    }
    $("#aspect").onchange()
    drag($("#crop"), (a,b,e) => {
      const move = e.target === $("#selection"), [l,t,r,d] = crop
      const corner = [...$("#selection").children].indexOf(e.target)
      if (corner >= 0) {
        a = corner % 2 ? l : r
        b = corner < 2 ? d : t
      }
      return (x,y) => {
        if (move) {
          const dx = clamp(x-a,-l,1-r), dy = clamp(y-b,-t,1-d)
          return draw([l+dx,t+dy,r+dx,d+dy])
        }
        if (ratio()) {
          const w = Math.min(Math.abs(x-a), ratio()*(y>b ? 1-b : b))
          x = a + Math.sign(x-a)*w
          y = b + (y>b ? 1 : -1)*w/ratio()
        }
        if (x!==a && y!==b) draw([Math.min(a,x),Math.min(b,y),Math.max(a,x),Math.max(b,y)])
      }
    })
    click("apply", () => request("crop",{box:crop}))
  }

  function erase() {
    panel.innerHTML = slider("radius",28,2,"Brush size") + button("wipe","Clear brush","reset") +
      "<p>Paint over a small object or blemish. The surrounding pixels will fill the marked area.</p>"
    ranges(panel)
    const scale = Math.min(1,1800/Math.max(...current.size))
    brush.width = Math.max(1,Math.round(current.size[0]*scale))
    brush.height = Math.max(1,Math.round(current.size[1]*scale))
    const ctx = brush.getContext("2d")
    ctx.lineCap = "round"
    ctx.strokeStyle = "#ff4165"
    const wipe = () => {
      ctx.clearRect(0,0,brush.width,brush.height)
      $("#apply").disabled = true
    }
    wipe()
    click("wipe", wipe)
    drag(brush, (x,y) => {
      ctx.lineWidth = $("#radius").value * brush.width / brush.clientWidth
      ctx.beginPath()
      ctx.moveTo(x*brush.width,y*brush.height)
      $("#apply").disabled = false
      return (u,v) => { ctx.lineTo(u*brush.width,v*brush.height); ctx.stroke() }
    })
    click("apply", () => request("erase",{brush:brush.toDataURL().split(",")[1]}))
  }

  function exportFields(parent, fmt) {
    parent.insertAdjacentHTML("beforeend", `<label>File format<select class="format">${options(formats)}</select></label>
      ${slider("quality",90,1)}<p class="formatNote"></p>`)
    const format = parent.querySelector(".format"), quality = parent.querySelector("#quality")
    format.value = fmt
    format.onchange = () => {
      quality.parentNode.hidden = format.value === "png"
      parent.querySelector(".formatNote").textContent = {jpg:"Transparent areas will be white.",png:"Lossless with transparency.",webp:"Supports transparency."}[format.value]
    }
    format.onchange()
    ranges(parent)
    return () => ({format:format.value,quality:+quality.value})
  }

  function download(data, name) {
    const link = document.createElement("a")
    const bytes = Uint8Array.fromBase64 ? Uint8Array.fromBase64(data) : Uint8Array.from(atob(data), c=>c.charCodeAt(0))
    link.href = URL.createObjectURL(new Blob([bytes], {type:"application/octet-stream"}))
    link.download = name
    link.click()
    setTimeout(() => URL.revokeObjectURL(link.href), 30000)
    toast(name + " · " + Math.ceil(bytes.length/1024).toLocaleString() + " KB")
  }

  function modal(heading, html) {
    $("#dialog-title").textContent = heading
    dialog.innerHTML = html
    $("#overlay").hidden = false
    $("#close").focus()
  }
  function close() {
    $("#overlay").hidden = true
    dialog.replaceChildren()
    root.focus()
  }
  click("close",close)
  $("#overlay").onclick = e => { if (e.target === $("#overlay")) close() }
  function samples() {
    modal("Try a sample", button("alpine","Mountain lake","samples")+button("portrait","Group portrait","faces"))
    for (const id of ["alpine","portrait"]) click(id, () => {
      close()
      request("sample",{portrait:id==="portrait"})
    })
  }
  click("export", () => commitFirst(() => {
    modal("Export image", '<p>'+ current.size.join(" × ")+ ' px</p>')
    const get = exportFields(dialog,"png")
    dialog.insertAdjacentHTML("beforeend", button("save","Download image","download","primary"))
    click("save", () => {
      const config = get()
      request("export", config, data => {
        close()
        download(data,current.name.replace(/\.[^.]+$/,"")+"-edited."+config.format)
      })
    })
  }))

  function batchTools() {
    panel.innerHTML = button("pick","Choose photos","open") + '<p id="chosen"></p>' +
      '<label>Filter<select id="filter">'+ options(Object.fromEntries(Object.keys(current.looks).map(k=>[k,title(k)]))) +'</select></label>'+
      '<label class="check"><input id="enhanceBatch" type="checkbox">Auto enhance</label>'+
      '<label>Max side (px)<input id="side" type="number" placeholder="Keep original size" min="1"></label>'
    $("#chosen").textContent = batch.length ? batch.length + " selected · " + batch.map(f=>f.name).join(", ") : "Up to 10 images, 30 MB total."
    $("#apply").disabled = !batch.length
    click("pick", () => pick(true))
    const get = exportFields(panel,"jpg")
    click("apply", async () => {
      const files = await readFiles(batch)
      if (files) request("batch", {...get(), files, side:+$("#side").value, preset:$("#filter").value,
        enhance:$("#enhanceBatch").checked}, data => download(data,"luma-photos.zip"))
    })
  }

  async function readFiles(files) {
    try {
      return await Promise.all(files.map(async f => {
        const data = await new Promise((resolve,reject) => {
          const reader = new FileReader()
          reader.onload = () => resolve(reader.result.split(",")[1])
          reader.onerror = reject
          reader.readAsDataURL(f)
        })
        return {name:f.name, data}
      }))
    } catch { toast("Couldn't read that file. Choose it again.") }
  }
  let pickingBatch
  function pick(multiple) {
    pickingBatch = multiple
    $("#files").value = ""
    $("#files").click()
  }
  async function openFiles(files, multiple) {
    if (!files.length) return
    if (files.some(f => f.size > 15*1024*1024)) return toast("Choose files up to 15 MB each.")
    if (files.length > 10 || files.reduce((n,f)=>n+f.size,0) > 30*1024*1024) return toast("Choose up to 10 files and 30 MB total.")
    if (multiple || files.length > 1) {
      batch = files
      if (tool === "batch") batchTools()
      else select("batch")
    } else {
      const read = await readFiles(files)
      if (read) request("open",read[0])
    }
  }
  click("open", () => pick(false))
  $("#files").onchange = e => openFiles([...e.target.files],pickingBatch)
  root.ondragover = e => e.preventDefault()
  root.ondrop = e => { e.preventDefault(); openFiles([...e.dataTransfer.files],tool==="batch") }

  function clamp(v,min=0,max=1) { return Math.min(max,Math.max(min,v)) }
  function drag(el,start) {
    el.onpointerdown = event => {
      event.preventDefault()
      el.setPointerCapture(event.pointerId)
      const rect = frame.getBoundingClientRect()
      const point = e => [clamp((e.clientX-rect.x)/rect.width),clamp((e.clientY-rect.y)/rect.height)]
      const move = start(...point(event),event)
      move(...point(event))
      el.onpointermove = e => move(...point(e))
      el.onlostpointercapture = () => el.onpointermove = null
    }
  }
  function divider(value) {
    split = clamp(value,3,97)
    $("#comparison").style.setProperty("--split",split+"%")
    $("#divider").setAttribute("aria-valuenow",Math.round(split))
  }
  drag($("#divider"), () => x => divider(100*x))
  $("#divider").onkeydown = e => {
    if (e.key === "ArrowRight" || e.key === "ArrowLeft") {
      e.preventDefault()
      divider(split + (e.key==="ArrowRight"?3:-3))
    }
  }
  function compare(on) {
    $("#comparison").hidden = !on
    $("#compare").classList.toggle("active",on)
    divider(split)
    if (on && !current.edited && !dirty()) toast("Try a filter or adjust a slider to see the difference.")
  }
  click("compare", () => compare($("#comparison").hidden))
  function setZoom(value) {
    if (!current) return
    const [w,h] = current.size
    const margin = viewport.clientWidth < 600 ? 24 : 52
    const fit = Math.min((viewport.clientWidth-margin)/w,(viewport.clientHeight-margin)/h)
    zoom = clamp(value || fit, Math.min(fit,0.05), Math.max(fit,4))
    frame.style.width = Math.max(1,Math.round(w*zoom))+"px"
    frame.style.height = Math.max(1,Math.round(h*zoom))+"px"
    $("#percent").textContent = Math.round(zoom*100)+"%"
    viewport.scrollLeft = (viewport.scrollWidth-viewport.clientWidth)/2
    viewport.scrollTop = (viewport.scrollHeight-viewport.clientHeight)/2
  }
  const observer = new ResizeObserver(() => setZoom())
  observer.observe(viewport)
  click("in", () => setZoom(zoom*1.25))
  click("out", () => setZoom(zoom/1.25))
  click("percent", () => setZoom(1))
  click("fit", () => setZoom())
  click("full", async () => {
    try { document.fullscreenElement ? await document.exitFullscreen() : await root.requestFullscreen() }
    catch { toast("Full screen is unavailable in this browser.") }
  })
  click("clear", () => {
    if (tool === "batch") batch = []
    select(tool,true)
  })
  click("undo", () => dirty() ? select(tool,true) : request("undo"))
  click("redo", () => request("redo"))
  click("reset", () => request("reset"))
  root.onkeydown = e => {
    if (e.key === "Escape") {
      if (!$("#overlay").hidden) close()
      else compare(false)
    }
    if (e.ctrlKey || e.metaKey) {
      const key = e.key.toLowerCase()
      if (["z","y","s","o"].includes(key)) {
        e.preventDefault()
        const id = {z:e.shiftKey ? "redo" : "undo",y:"redo",s:"export",o:"open"}[key]
        $("#"+id).click()
      }
    }
  }
  return receive
}

export default function({parentElement, data, setTriggerValue}) {
  const root = parentElement.querySelector("#studio")
  root.send = setTriggerValue
  root.receive ??= mount(root)
  root.receive(data)
}
