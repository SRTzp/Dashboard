#!/usr/bin/env python3
"""VS1 — shared view openers + the 'calm card' audit (no inner borders / boxed sub-cards inside a card · tags are plain text)."""
import os, sys
import net_stub
import re1d_common as K
from re1d_common import js, launch

HERE = os.path.dirname(os.path.abspath(__file__))
SHOTS = os.path.join(HERE, "..", "docs", "screenshots")
CLK = "2026-11-19T12:00:00+07:00"


def today(pw, w=1440, h=900):
    import run_tests_lrf as LF
    b, page, ce, pe = launch(pw, w, h, c=LF.cards_today())
    LF.today(page)
    return b, page, pe


def plan(pw, w=1440, h=900):
    import run_tests_lr3 as L3
    b, page, ce, pe = launch(pw, w, h, c=L3.cards_board())
    js(page, "()=>{ serverConfirmed = true; stateFromServer = true; switchTab('plan'); }"); page.wait_for_timeout(700)
    return b, page, pe


def watch(pw, w=1440, h=900, view="wl", ideas=False):
    import lr5_common as C
    b, page, pe = C.open_watch(pw, w, h, ideas=ideas)
    js(page, "(v)=>{ switchTab('watch'); wlSetView(v); }", view); page.wait_for_timeout(700)
    return b, page, pe


def screen(pw, w=1440, h=900):
    import rs2a_common as R
    b, page, pe, ce = R.open_screen(pw, w, h)
    return b, page, pe


def journal(pw, w=1440, h=900):
    import lr5b_common as JC
    b, page, pe = JC.open_journal(pw, w, h)
    return b, page, pe


def port(pw, w=1440, h=900):
    import lr5c_common as P5
    return P5.open_port(pw, w, h)


# card = a visible white (or near-white) rounded box. Inside it: any element that draws a box border (all four sides, or a left/right border that is not the 3px port bar,
# or a border wider than 1px) is a 'boxed sub-card'. A single 1px top/bottom hairline is the allowed row divider. Buttons / inputs / selects / pills / chips / icons are controls, not boxes.
AUDIT_JS = r"""()=>{
  const vis = e => e.getClientRects().length > 0 && getComputedStyle(e).visibility !== 'hidden';
  const isCard = e => { const cs = getComputedStyle(e); const bg = cs.backgroundColor; const r = parseFloat(cs.borderTopLeftRadius) || 0;
    return r >= 12 && /^rgb\(2[45]\d, 2[45]\d, 2[45]\d\)$|^rgb\(255, 255, 255\)$|^rgba\(255, 255, 255, (1|0\.9\d*)\)$/.test(bg) && e.getBoundingClientRect().width > 220; };
  const CTRL = /^(BUTTON|INPUT|SELECT|TEXTAREA|OPTION|SVG|IMG|KBD)$/;
  const sel = e => e.tagName.toLowerCase() + (e.id ? '#' + e.id : '') + (e.className && typeof e.className === 'string' ? '.' + e.className.trim().split(/\s+/).slice(0, 3).join('.') : '');
  const w = (cs, s) => (cs['border' + s + 'Style'] !== 'none' && cs['border' + s + 'Style'] !== 'hidden') ? parseFloat(cs['border' + s + 'Width']) || 0 : 0;
  const cards = [...document.querySelectorAll('body *')].filter(e => vis(e) && isCard(e));
  const top = cards.filter(c => !cards.some(o => o !== c && o.contains(c)));
  const bad = [], seen = new Set();
  top.forEach(card => {
    card.querySelectorAll('*').forEach(e => {
      if(!vis(e) || CTRL.test(e.tagName.toUpperCase()) || seen.has(e)) return;
      if(e.closest('button,select,.pill,.chip,.pl,[data-pill]')) return;
      const cs = getComputedStyle(e), t = w(cs, 'Top'), r = w(cs, 'Right'), b = w(cs, 'Bottom'), l = w(cs, 'Left');
      if(!(t || r || b || l)) return;
      const rect = e.getBoundingClientRect(); if(rect.width < 40 || rect.height < 14) return;
      if(e.getAttribute('role') === 'button' && rect.height <= 40) return;
      const radius = parseFloat(cs.borderTopLeftRadius) || 0;
      const hair = (t || b) && !r && !l && Math.max(t, b) <= 1.01;
      const portBar = l >= 2.5 && l <= 3.5 && !t && !r && !b;
      if(hair || portBar) return;
      if(radius >= Math.min(rect.height, 40) / 2 - 0.5 && rect.height <= 34) return;          // a pill (state)
      seen.add(e); bad.push({el: sel(e), card: sel(card), w: [t, r, b, l].join('/'), size: Math.round(rect.width) + 'x' + Math.round(rect.height), txt: (e.innerText || '').replace(/\s+/g, ' ').slice(0, 30)});
    });
  });
  const cardInfo = top.map(c => { const cs = getComputedStyle(c); return {el: sel(c), bw: [w(cs,'Top'), w(cs,'Right'), w(cs,'Bottom'), w(cs,'Left')].join('/'), r: cs.borderTopLeftRadius, mb: cs.marginBottom, sh: cs.boxShadow === 'none' ? 'none' : 'shadow', bg: cs.backgroundColor, sz: Math.round(c.getBoundingClientRect().width)}; });
  return {cards: top.length, bad, cardInfo};
}"""

# a tag (COMP / MOM / SAT / XAU / THEME / WATCH / NEWS / FLOW ...) is plain text: no fill, no border
TAG_JS = r"""()=>{
  const out = [];
  document.querySelectorAll('.re2-row .tag,.lr-tag,.lr5-tag,.lr2-tg,.tdTag,.sc[data-port]').forEach(e => {
    if(e.getClientRects().length === 0) return;
    const cs = getComputedStyle(e); const bg = cs.backgroundColor; const bw = ['Top','Right','Bottom','Left'].map(s => cs['border' + s + 'Style'] !== 'none' ? parseFloat(cs['border' + s + 'Width']) || 0 : 0);
    if((bg !== 'rgba(0, 0, 0, 0)' && bg !== 'transparent') || bw.some(x => x > 0)) out.push({el: e.tagName.toLowerCase() + '.' + (e.className || '').toString().trim().split(/\s+/).slice(0, 3).join('.'), bg, txt: (e.innerText || '').slice(0, 12)});
  });
  return out;
}"""

# every caps label in the app = ONE style: 11px · letter-spacing .07em · muted grey (tags/pills excluded: they are state/port text)
LABEL_JS = r"""()=>{
  const out = {};
  document.querySelectorAll('body *').forEach(e => {
    if(e.getClientRects().length === 0 || !e.childNodes.length) return;
    if(![...e.childNodes].some(n => n.nodeType === 3 && n.textContent.trim())) return;
    const cs = getComputedStyle(e); if(cs.textTransform !== 'uppercase') return;
    if(e.closest('button,.pill,.st,.tag,.sc,.lr-tag,.lr5-tag,.lr2-tg,.wc3-pill,.lr5-nh,.rs2-ct,[class*=chip]')) return;
    const k = cs.fontSize + ' | ' + cs.letterSpacing + ' | ' + cs.color;
    (out[k] = out[k] || []).push(e.tagName.toLowerCase() + '.' + (e.className || '').toString().trim().split(/\s+/).slice(0, 2).join('.') + ':' + (e.innerText || '').trim().slice(0, 14));
  });
  return out;
}"""
