(function () {
	var modal = document.getElementById('modal');
	var title = document.getElementById('m-title');
	var content = document.getElementById('m-content');
	function openTask(b) {
			var tpl = document.getElementById('task-' + b.dataset.task);
			var frag = tpl.content.cloneNode(true);
			title.innerHTML = '';
			title.appendChild(frag.querySelector('h3'));
			content.innerHTML = '';
			content.appendChild(frag);
			if (typeof modal.showModal === 'function') modal.showModal(); else modal.setAttribute('open', '');
			content.scrollTop = 0; modal.scrollTop = 0;
	}
	document.querySelectorAll('.sub[data-task]').forEach(function (b) {
		b.addEventListener('click', function () { openTask(b); });
		b.addEventListener('keydown', function (e) { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); openTask(b); } });
	});
	modal.querySelector('.m-close').addEventListener('click', function () { modal.close(); });
	modal.addEventListener('click', function (e) { if (e.target === modal) modal.close(); });
})();
</script>
<script>
(function () {
	var DEPS = /*__DEPS__*/{};
	var LABEL = /*__LABEL__*/{};
	var POST = {};
	Object.keys(DEPS).forEach(function (k) { DEPS[k].forEach(function (d) { (POST[d] = POST[d] || []).push(k); }); });
	var cards = {};
	document.querySelectorAll('.story[data-sid]').forEach(function (el) { cards[el.dataset.sid] = el; });
	Object.keys(cards).forEach(function (sid) {
		var el = cards[sid], pre = DEPS[sid] || [], post = POST[sid] || [];
		if (!pre.length && !post.length) return;
		var p = document.createElement('p');
		p.className = 'dep-info';
		var html = '';
		if (pre.length) html += '<b>Depends on:</b> ' + pre.map(function (d) { return '<a href="#s-' + d + '" data-go="' + d + '">' + LABEL[d] + '</a>'; }).join(', ');
		if (post.length) html += (html ? '<br>' : '') + '<span class="unlocks"><b>Unlocks:</b> ' + post.length + (post.length === 1 ? ' story' : ' stories') + '</span>';
		p.innerHTML = html;
		var h = el.querySelector('h3');
		h.parentNode.insertBefore(p, h.nextSibling);
	});
	var svg = document.createElementNS('http://www.w3.org/2000/svg', 'svg');
	svg.id = 'dep-svg';
	svg.innerHTML = '<defs><marker id="ah-pre" viewBox="0 0 10 10" refX="9" refY="5" markerUnits="userSpaceOnUse" markerWidth="14" markerHeight="14" orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="#2563eb"/></marker><marker id="ah-post" viewBox="0 0 10 10" refX="9" refY="5" markerUnits="userSpaceOnUse" markerWidth="14" markerHeight="14" orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="#ea580c"/></marker><marker id="dot-pre" viewBox="0 0 10 10" refX="5" refY="5" markerUnits="userSpaceOnUse" markerWidth="10" markerHeight="10"><circle cx="5" cy="5" r="4" fill="#2563eb"/></marker><marker id="dot-post" viewBox="0 0 10 10" refX="5" refY="5" markerUnits="userSpaceOnUse" markerWidth="10" markerHeight="10"><circle cx="5" cy="5" r="4" fill="#ea580c"/></marker></defs><g id="dep-lines"></g>';
	document.body.appendChild(svg);
	document.body.style.position = 'relative';
	var lines = svg.querySelector('#dep-lines');
	var on = false, pinned = null, current = null;
	on = true;
	function box(el) {
		var r = el.getBoundingClientRect(), b = document.body.getBoundingClientRect();
		return {x: r.left - b.left, y: r.top - b.top, w: r.width, h: r.height};
	}
	function rounded(pts) {
		var R = 12, d = 'M' + pts[0][0] + ',' + pts[0][1];
		for (var k = 1; k < pts.length - 1; k++) {
			var p = pts[k - 1], c = pts[k], n = pts[k + 1];
			var l1 = Math.hypot(c[0] - p[0], c[1] - p[1]), l2 = Math.hypot(n[0] - c[0], n[1] - c[1]);
			var r = Math.min(R, l1 / 2, l2 / 2);
			if (r < 0.5) { d += ' L' + c[0] + ',' + c[1]; continue; }
			var a = [c[0] - (c[0] - p[0]) / l1 * r, c[1] - (c[1] - p[1]) / l1 * r];
			var b = [c[0] + (n[0] - c[0]) / l2 * r, c[1] + (n[1] - c[1]) / l2 * r];
			d += ' L' + a[0] + ',' + a[1] + ' Q' + c[0] + ',' + c[1] + ' ' + b[0] + ',' + b[1];
		}
		var last = pts[pts.length - 1];
		return d + ' L' + last[0] + ',' + last[1];
	}
	function side(A, B) {
		if (A.y + A.h <= B.y + 4) return 'down';
		if (B.y + B.h <= A.y + 4) return 'up';
		return A.x < B.x ? 'right' : 'left';
	}
	var OPP = {down: 'up', up: 'down', right: 'left', left: 'right'};
	function route(e) {
		var A = e.A, B = e.B, GAP = 14, LANE = 9, pts;
		if (e.side === 'down' || e.side === 'up') {
			var dn = e.side === 'down';
			var x1 = A.x + A.w / 2 + (e.ko - (e.no - 1) / 2) * GAP;
			var x2 = B.x + B.w / 2 + (e.ki - (e.ni - 1) / 2) * GAP;
			var y1 = dn ? A.y + A.h : A.y, y2 = dn ? B.y - 2 : B.y + B.h + 2;
			var my = y1 + (dn ? 1 : -1) * (10 + e.ko * LANE);
			pts = [[x1, y1], [x1, my], [x2, my], [x2, y2]];
		} else {
			var rt = e.side === 'right';
			var ya = A.y + 26 + e.ko * GAP, yb = B.y + 26 + e.ki * GAP;
			ya = Math.min(ya, A.y + A.h - 10); yb = Math.min(yb, B.y + B.h - 10);
			var xa = rt ? A.x + A.w : A.x, xb = rt ? B.x - 2 : B.x + B.w + 2;
			var sp = Math.min(LANE, 36 / Math.max(1, e.nl - 1));
			var mx = xb + (rt ? -1 : 1) * (10 + e.li * sp);
			pts = [[xa, ya], [mx, ya], [mx, yb], [xb, yb]];
		}
		return rounded(pts);
	}
	function draw(e) {
		var d = route(e);
		var halo = document.createElementNS('http://www.w3.org/2000/svg', 'path');
		halo.setAttribute('d', d);
		halo.setAttribute('class', 'halo');
		lines.appendChild(halo);
		var p = document.createElementNS('http://www.w3.org/2000/svg', 'path');
		p.setAttribute('d', d);
		p.setAttribute('class', e.cls);
		p.setAttribute('marker-end', 'url(#ah-' + e.cls + ')');
		p.setAttribute('marker-start', 'url(#dot-' + e.cls + ')');
		lines.appendChild(p);
	}
	function drawAll(edges) {
		var outN = {}, inN = {}, outI = {}, inI = {}, laneI = {};
		edges.forEach(function (e) {
			e.A = box(cards[e.from]); e.B = box(cards[e.to]); e.side = side(e.A, e.B);
			e.okey = e.from + ':' + e.side; e.ikey = e.to + ':' + OPP[e.side];
			outN[e.okey] = (outN[e.okey] || 0) + 1; inN[e.ikey] = (inN[e.ikey] || 0) + 1;
		});
		edges.sort(function (a, b) { return (a.B.y - b.B.y) || (a.B.x - b.B.x) || (a.A.y - b.A.y); });
		edges.forEach(function (e) {
			e.ko = outI[e.okey] = (outI[e.okey] === undefined ? 0 : outI[e.okey] + 1);
			e.ki = inI[e.ikey] = (inI[e.ikey] === undefined ? 0 : inI[e.ikey] + 1);
			e.no = outN[e.okey]; e.ni = inN[e.ikey];
			e.lkey = 'L:' + Math.round(e.B.x) + ':' + e.side;
			e.li = laneI[e.lkey] = (laneI[e.lkey] === undefined ? 0 : laneI[e.lkey] + 1);
		});
		edges.forEach(function (e) { e.nl = laneI[e.lkey] + 1; });
		edges.forEach(draw);
	}
	function clear() {
		lines.innerHTML = '';
		document.body.classList.remove('deps-focus');
		document.querySelectorAll('.dep-self,.dep-pre,.dep-post').forEach(function (el) { el.classList.remove('dep-self', 'dep-pre', 'dep-post'); });
		current = null;
	}
	function show(sid) {
		clear();
		if (!on || !sid || !cards[sid]) return;
		current = sid;
		svg.setAttribute('width', document.documentElement.scrollWidth);
		svg.setAttribute('height', document.body.scrollHeight);
		document.body.classList.add('deps-focus');
		cards[sid].classList.add('dep-self');
		var edges = [];
		(DEPS[sid] || []).forEach(function (d) { if (cards[d]) { cards[d].classList.add('dep-pre'); edges.push({from: d, to: sid, cls: 'pre'}); } });
		(POST[sid] || []).forEach(function (d) { if (cards[d]) { cards[d].classList.add('dep-post'); edges.push({from: sid, to: d, cls: 'post'}); } });
		drawAll(edges);
	}
	function setOn(v) {
		on = v;
		document.body.classList.toggle('deps-on', v);
		pinned = null;
		clear();
	}
	Object.keys(cards).forEach(function (sid) {
		var el = cards[sid];
		el.addEventListener('mouseenter', function () { if (on && !pinned) show(sid); });
		el.addEventListener('mouseleave', function () { if (on && !pinned) clear(); });
		el.addEventListener('focus', function () { if (on && !pinned) show(sid); });
		el.addEventListener('click', function (e) {
			if (!on) return;
			var go = e.target.closest('[data-go]');
			if (go) { e.preventDefault(); var t = cards[go.dataset.go]; if (t) { t.scrollIntoView({behavior: 'smooth', block: 'center'}); pinned = go.dataset.go; show(pinned); } return; }
			if (e.target.closest('button, a, .sub')) return;
			pinned = pinned === sid ? null : sid;
			if (pinned) show(sid); else clear();
		});
	});
	document.addEventListener('keydown', function (e) { if (e.key === 'Escape' && on) { pinned = null; clear(); } });
	window.addEventListener('resize', function () { if (current) show(current); });
	setOn(on);
})();
(function () {
	var box = document.getElementById('sync-warn');
	var age = document.getElementById('sync-age');
	if (!box || !age) return;
	var synced = new Date(box.dataset.synced + 'T00:00:00');
	var days = Math.floor((Date.now() - synced.getTime()) / 86400000);
	if (isNaN(days) || days < 0) return;
	age.textContent = days === 0 ? ' (today)' : days === 1 ? ' (1 day ago)' : ' (' + days + ' days ago)';
	if (days >= 7) box.classList.add('stale');
})();
