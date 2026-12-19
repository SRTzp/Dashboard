# Today design tokens

Extracted from the CSS cascade in `Trading-V4.9.html`. Values are expressed using the browser’s CSS serialization where applicable. The copied component rules keep the source order, media queries and container queries. The variables and component rules apply to the modern Today renderer. Source SHA-256 `a9ba2be29f4372011d82bd217f9bcf6c640edb76789b99c39d3acd7bf9e12716`.

## Engine control adaptations

| Control | Mockup value or component | Reason |
| --- | --- | --- |
| Momentum strip | `#142442`, the first stop of the mockup strip | Owner requested solid navy. The source reference uses a gradient. |
| Weekly and daily cap | Mockup warning red `#ff9188` | The engine highlights only an active limit. |
| Date, row and strategy disclosures | Mockup muted link typography | The mockup’s plus glyph keeps the existing content actionable and removes the chevrons. |
| Weekend primary action | Mockup dark `#191b21` | Routes to the existing next checklist step. |
| Market and To do | Mockup card, line and label styling | Owner-approved engine controls below the Daily cards. |
| Weekend week range | Mockup hero typography | Current Monday–Sunday ICT range replaces the mockup selector. |

### Nearest source values

| Requested adapter value | Source token value |
| --- | --- |
| `110px` | `115px` |
| `#ffaaaa` | `#c23437` |

## Pixel review

Chromium at DPR 1, with the same local fixture and matching viewports. The capture seeds values where the prototype has a data slot and leaves its action rules intact. Every unequal RGB pixel is red in the overlay. The percentages include antialiasing and pixel displacement when a row wraps or is added.

| Mode | 1440×900 changed pixels | 390×844 changed pixels |
| --- | ---: | ---: |
| Daily | 35.75% | 50.65% |
| Weekend | 39.23% | 34.32% |

| Region | Classification | Why it differs |
| --- | --- | --- |
| Daily Do now, position and idea rows | Data | Engine urgency and eligibility determine the rows, order, actual Homework action and +N. The mockup’s Sell ⅓ is assigned by sample-list position. Both views use the real due-Ideas count. |
| Daily disclosures, Market and To do | Data | These expose existing engine inputs and actions. Market and To do stay below the cards per owner decision. |
| Daily actions and Weekend headings | No-Thai rule | Fixed dashboard UI labels use English. |
| Momentum counter and warnings | Active rule state | The fixture exceeds its configured entries cap. Pause, streak and Lev lock render only when active. |
| Weekend hero and checklist | Data | The real ICT week, completion count, per-strategy stop review, editor and import tools replace the prototype picker and its simulated checklist. |
| Momentum fill | Owner styling | The requested solid navy uses the first color of the mockup’s gradient. |
| Residual visual differences | Open | Some row heights and action alignment still differ. The screenshots are a review checkpoint, and the pixel gate remains open. |

Both modes fit at 1440×900. Plan, Flow, Watch, Journal and Port were pixel-identical in a separate desktop check against the baseline. A local interaction check covered broker, position and deadline disclosures, Weekend imports and strategy fields, and independent account selection. Regression suites remain gated on visual approval.

## Extracted values

| Property family | CSS variable | Mockup value | Example source selector |
| --- | --- | --- | --- |
| backdrop-filter | `--v491-backdrop-filter-blur-16px` | `blur(16px)` | `.nav` |
| backdrop-filter | `--v491-backdrop-filter-blur-22px` | `blur(22px)` | `.topbar` |
| backdrop-filter | `--v491-backdrop-filter-none` | `none` | `.topbar` |
| background | `--v491-background-currentcolor` | `currentcolor` | `.dot` |
| background | `--v491-background-9` | `linear-gradient(110deg, rgb(238, 245, 255), rgb(242, 248, 255))` | `body[data-page="0"] .page .actions .row:first-child` |
| background | `--v491-background-10` | `linear-gradient(110deg, rgb(255, 244, 228), rgb(255, 251, 246))` | `body[data-page="0"] .page .actions .row:first-child:has(.circle.amber)` |
| background | `--v491-background-8` | `linear-gradient(110deg, rgb(60, 39, 48), rgb(131, 66, 43))` | `.riskline.limited` |
| background | `--v491-background-6` | `linear-gradient(120deg, rgb(255, 255, 255), rgba(255, 255, 255, 0.863))` | `.card:has(.actions)` |
| background | `--v491-background-3` | `linear-gradient(140deg, rgb(54, 73, 117), rgb(14, 29, 57))` | `.mark` |
| background | `--v491-background-4` | `linear-gradient(145deg,var(--pale),white 40%)` | `.board .card:has(.dot.green), .board .card:has(.dot.blue), .board .card:has(.dot.purple)` |
| background | `--v491-background-7` | `linear-gradient(90deg, rgb(255, 251, 245), transparent)` | `.actions .row:nth-child(2)` |
| background | `--v491-background-none` | `none` | `button` |
| background | `--v491-background-5` | `radial-gradient(50% 150% at 96% 110%, rgb(20, 111, 135), transparent), linear-gradient(116deg, rgb(20, 36, 66), rgb(34, 57, 108) 60%, rgb(26, 64, 101))` | `.riskline, .hero` |
| color | `--v491-color-006846` | `#006846` | `Mockup style declaration` |
| color | `--v491-color-0666cf` | `#0666cf` | `body` |
| color | `--v491-color-087b58` | `#087b58` | `body` |
| color | `--v491-color-142442` | `#142442` | `Mockup style declaration` |
| color | `--v491-color-191a1e` | `#191a1e` | `Mockup style declaration` |
| color | `--v491-color-191b21` | `#191b21` | `Mockup style declaration` |
| color | `--v491-color-1b62ca` | `#1b62ca` | `body` |
| color | `--v491-color-55647b` | `#55647b` | `Mockup style declaration` |
| color | `--v491-color-646974` | `#646974` | `Mockup style declaration` |
| color | `--v491-color-696d78` | `#696d78` | `body` |
| color | `--v491-color-6ae6c6` | `#6ae6c6` | `Mockup style declaration` |
| color | `--v491-color-7653be` | `#7653be` | `body` |
| color | `--v491-color-8191a5` | `#8191a5` | `Mockup style declaration` |
| color | `--v491-color-a11a38` | `#a11a38` | `Mockup style declaration` |
| color | `--v491-color-ae5808` | `#ae5808` | `body` |
| color | `--v491-color-c23437` | `#c23437` | `body` |
| color | `--v491-color-d9edff` | `#d9edff` | `Mockup style declaration` |
| color | `--v491-color-dbe8ff` | `#dbe8ff` | `body` |
| color | `--v491-color-dbf6ea` | `#dbf6ea` | `Mockup style declaration` |
| color | `--v491-color-e2f5f3` | `#e2f5f3` | `body` |
| color | `--v491-color-e3f7f1` | `#e3f7f1` | `.board .card:has(.dot.green)` |
| color | `--v491-color-e7f0ff` | `#e7f0ff` | `.board .card:has(.dot.blue)` |
| color | `--v491-color-e9eaef` | `#e9eaef` | `body` |
| color | `--v491-color-ecf4ff` | `#ecf4ff` | `Mockup style declaration` |
| color | `--v491-color-eef5ff` | `#eef5ff` | `body` |
| color | `--v491-color-f0ebff` | `#f0ebff` | `.board .card:has(.dot.purple)` |
| color | `--v491-color-f2f3f6` | `#f2f3f6` | `Mockup style declaration` |
| color | `--v491-color-f3f8ff` | `#f3f8ff` | `Mockup style declaration` |
| color | `--v491-color-f9efed` | `#f9efed` | `body[data-state="locked"]` |
| color | `--v491-color-ff9188` | `#ff9188` | `Mockup style declaration` |
| color | `--v491-color-ffe5eb` | `#ffe5eb` | `Mockup style declaration` |
| color | `--v491-color-ffe7d1` | `#ffe7d1` | `body[data-state="locked"]` |
| color | `--v491-color-fff3e4` | `#fff3e4` | `Mockup style declaration` |
| color | `--v491-color-ffffff21` | `#ffffff21` | `Mockup style declaration` |
| color | `--v491-color-ffffff35` | `#ffffff35` | `Mockup style declaration` |
| color | `--v491-color-ffffffb0` | `#ffffffb0` | `Mockup style declaration` |
| color | `--v491-color-rgb-0-104-70` | `rgb(0, 104, 70)` | `.side` |
| color | `--v491-color-rgb-0-92-184` | `rgb(0, 92, 184)` | `.pill:hover` |
| color | `--v491-color-rgb-100-105-116` | `rgb(100, 105, 116)` | `.tag` |
| color | `--v491-color-rgb-100-229-192` | `rgb(100, 229, 192)` | `.mark i:last-child` |
| color | `--v491-color-rgb-102-170-255` | `rgb(102, 170, 255)` | `button:focus-visible` |
| color | `--v491-color-rgb-103-118-141` | `rgb(103, 118, 141)` | `.page h2 small` |
| color | `--v491-color-rgb-106-230-198` | `rgb(106, 230, 198)` | `.riskline .bar` |
| color | `--v491-color-rgb-117-223-175` | `rgb(117, 223, 175)` | `.mark i:last-child` |
| color | `--v491-color-rgb-129-145-165` | `rgb(129, 145, 165)` | `.hdr45 svg` |
| color | `--v491-color-rgb-131-144-161` | `rgb(131, 144, 161)` | `.market46.m3 i` |
| color | `--v491-color-rgb-133-240-221` | `rgb(133, 240, 221)` | `.riskline .link, .hero .link` |
| color | `--v491-color-rgb-145-88-0` | `rgb(145, 88, 0)` | `.big45` |
| color | `--v491-color-rgb-146-84-0` | `rgb(146, 84, 0)` | `.focus46 .big45` |
| color | `--v491-color-rgb-157-80-6` | `rgb(157, 80, 6)` | `.tag.amber` |
| color | `--v491-color-rgb-161-26-56` | `rgb(161, 26, 56)` | `.side.down` |
| color | `--v491-color-rgb-17-34-51` | `rgb(17, 34, 51)` | `.page .card.hero select#w45` |
| color | `--v491-color-rgb-18-109-229` | `rgb(18, 109, 229)` | `.hdr45:hover svg` |
| color | `--v491-color-rgb-180-95-10` | `rgb(180, 95, 10)` | `.circle.amber` |
| color | `--v491-color-rgb-19-151-112` | `rgb(19, 151, 112)` | `.market46.m0 i` |
| color | `--v491-color-rgb-194-211-235` | `rgb(194, 211, 235)` | `.riskline > span, .hero small` |
| color | `--v491-color-rgb-2-108-206` | `rgb(2, 108, 206)` | `.stance46:hover` |
| color | `--v491-color-rgb-20-111-231` | `rgb(20, 111, 231)` | `body[data-page="0"] .page .actions .row:focus-visible` |
| color | `--v491-color-rgb-20-123-228` | `rgb(20, 123, 228)` | `button:focus-visible` |
| color | `--v491-color-rgb-20-95-174` | `rgb(20, 95, 174)` | `.sg41` |
| color | `--v491-color-rgb-206-68-68` | `rgb(206, 68, 68)` | `.market46.m2 i` |
| color | `--v491-color-rgb-217-224-235` | `rgb(217, 224, 235)` | `input, select, textarea` |
| color | `--v491-color-rgb-217-229-255` | `rgb(217, 229, 255)` | `.hero p` |
| color | `--v491-color-rgb-219-246-234` | `rgb(219, 246, 234)` | `.side` |
| color | `--v491-color-rgb-221-150-38` | `rgb(221, 150, 38)` | `.market46 i` |
| color | `--v491-color-rgb-221-222-228` | `rgb(221, 222, 228)` | `.nav` |
| color | `--v491-color-rgb-223-237-255` | `rgb(223, 237, 255)` | `.hero small` |
| color | `--v491-color-rgb-224-226-231` | `rgb(224, 226, 231)` | `.metrics > * + *` |
| color | `--v491-color-rgb-229-248-239` | `rgb(229, 248, 239)` | `.circle.green` |
| color | `--v491-color-rgb-23-25-30` | `rgb(23, 25, 30)` | `.seg .on` |
| color | `--v491-color-rgb-23-38-62` | `rgb(23, 38, 62)` | `.seg .on` |
| color | `--v491-color-rgb-233-234-238` | `rgb(233, 234, 238)` | `.seg` |
| color | `--v491-color-rgb-233-237-241` | `rgb(233, 237, 241)` | `body[data-page="0"] .page .actions .row:nth-child(n+3)` |
| color | `--v491-color-rgb-233-242-255` | `rgb(233, 242, 255)` | `.sg41` |
| color | `--v491-color-rgb-233-243-255` | `rgb(233, 243, 255)` | `.circle.blue` |
| color | `--v491-color-rgb-233-247-240` | `rgb(233, 247, 240)` | `.tag.green` |
| color | `--v491-color-rgb-233-248-241` | `rgb(233, 248, 241)` | `body[data-page="0"] .page .actions .row:first-child:not(:only-child):has(.green)` |
| color | `--v491-color-rgb-234-242-254` | `rgb(234, 242, 254)` | `.nav .on, .nav button:hover` |
| color | `--v491-color-rgb-235-237-242` | `rgb(235, 237, 242)` | `.bar` |
| color | `--v491-color-rgb-235-244-255` | `rgb(235, 244, 255)` | `.tag.blue` |
| color | `--v491-color-rgb-236-244-255` | `rgb(236, 244, 255)` | `.mini` |
| color | `--v491-color-rgb-237-240-243` | `rgb(237, 240, 243)` | `.setup41` |
| color | `--v491-color-rgb-237-249-243` | `rgb(237, 249, 243)` | `body[data-page="0"] .page .actions .row:first-child:has(.circle.green)` |
| color | `--v491-color-rgb-238-242-248` | `rgb(238, 242, 248)` | `.metrics` |
| color | `--v491-color-rgb-239-243-248` | `rgb(239, 243, 248)` | `.due45` |
| color | `--v491-color-rgb-239-245-255` | `rgb(239, 245, 255)` | `body[data-page="0"] .page .actions .row:first-child:not(:only-child)` |
| color | `--v491-color-rgb-24-36-54` | `rgb(24, 36, 54)` | `body[data-page="0"] .page .actions .row` |
| color | `--v491-color-rgb-24-40-65` | `rgb(24, 40, 65)` | `input, select, textarea` |
| color | `--v491-color-rgb-240-241-244` | `rgb(240, 241, 244)` | `.ico` |
| color | `--v491-color-rgb-241-244-250` | `rgb(241, 244, 250)` | `.circle` |
| color | `--v491-color-rgb-242-237-254` | `rgb(242, 237, 254)` | `.tag.purple` |
| color | `--v491-color-rgb-242-243-246` | `rgb(242, 243, 246)` | `.tag` |
| color | `--v491-color-rgb-242-244-248` | `rgb(242, 244, 248)` | `body` |
| color | `--v491-color-rgb-243-248-255` | `rgb(243, 248, 255)` | `.hero .key` |
| color | `--v491-color-rgb-244-248-252` | `rgb(244, 248, 252)` | `body[data-page="0"] .page .actions .row:not(:first-child):hover` |
| color | `--v491-color-rgb-245-245-247` | `rgb(245, 245, 247)` | `body` |
| color | `--v491-color-rgb-245-247-250` | `rgb(245, 247, 250)` | `.inside` |
| color | `--v491-color-rgb-246-247-249` | `rgb(246, 247, 249)` | `.metrics` |
| color | `--v491-color-rgb-247-249-252` | `rgb(247, 249, 252)` | `input, select, textarea` |
| color | `--v491-color-rgb-25-26-30` | `rgb(25, 26, 30)` | `body` |
| color | `--v491-color-rgb-25-27-33` | `rgb(25, 27, 33)` | `.mark` |
| color | `--v491-color-rgb-255-229-235` | `rgb(255, 229, 235)` | `.side.down` |
| color | `--v491-color-rgb-255-242-226` | `rgb(255, 242, 226)` | `.circle.amber` |
| color | `--v491-color-rgb-255-243-228` | `rgb(255, 243, 228)` | `.tag.amber` |
| color | `--v491-color-rgb-255-244-221` | `rgb(255, 244, 221)` | `.focus46 .big45` |
| color | `--v491-color-rgb-255-246-228` | `rgb(255, 246, 228)` | `.big45` |
| color | `--v491-color-rgb-255-246-231` | `rgb(255, 246, 231)` | `body[data-page="0"] .page .actions .row:first-child:not(:only-child):has(.amber)` |
| color | `--v491-color-rgb-255-255-255` | `rgb(255, 255, 255)` | `.mark i` |
| color | `--v491-color-rgb-38-58-80` | `rgb(38, 58, 80)` | `.market46` |
| color | `--v491-color-rgb-43-72-108` | `rgb(43, 72, 108)` | `.ico` |
| color | `--v491-color-rgb-6-99-197` | `rgb(6, 99, 197)` | `.mini` |
| color | `--v491-color-rgb-65-104-179` | `rgb(65, 104, 179)` | `.idx` |
| color | `--v491-color-rgb-67-85-118` | `rgb(67, 85, 118)` | `.circle` |
| color | `--v491-color-rgb-72-92-116` | `rgb(72, 92, 116)` | `.due45` |
| color | `--v491-color-rgb-75-111-153` | `rgb(75, 111, 153)` | `.sec45` |
| color | `--v491-color-rgb-77-89-113` | `rgb(77, 89, 113)` | `label` |
| color | `--v491-color-rgb-77-96-121` | `rgb(77, 96, 121)` | `.heading small` |
| color | `--v491-color-rgb-8-104-215` | `rgb(8, 104, 215)` | `.sg41` |
| color | `--v491-color-rgb-82-105-135` | `rgb(82, 105, 135)` | `.heading .scenario` |
| color | `--v491-color-rgb-85-100-123` | `rgb(85, 100, 123)` | `.stance46, .focus46 .big45` |
| color | `--v491-color-rgb-86-91-100` | `rgb(86, 91, 100)` | `.nav button` |
| color | `--v491-color-rgb-87-91-101` | `rgb(87, 91, 101)` | `.seg button` |
| color | `--v491-color-rgb-9-105-213` | `rgb(9, 105, 213)` | `.pill` |
| color | `--v491-color-rgb-93-109-128` | `rgb(93, 109, 128)` | `.market46 span` |
| color | `--v491-color-rgb-94-106-124` | `rgb(94, 106, 124)` | `body[data-page="0"] .page .actions .row small` |
| color | `--v491-color-rgba-20-38-74-0d05` | `rgba(20, 38, 74, 0.05)` | `.seg` |
| color | `--v491-color-44` | `rgba(252, 252, 254, 0.97)` | `.nav` |
| color | `--v491-color-70` | `rgba(255, 255, 255, 0.13)` | `.hero .mini` |
| color | `--v491-color-84` | `rgba(255, 255, 255, 0.15)` | `.hero .mini` |
| color | `--v491-color-85` | `rgba(255, 255, 255, 0.19)` | `.hero .row` |
| color | `--v491-color-66` | `rgba(255, 255, 255, 0.208)` | `.riskline .bar` |
| color | `--v491-color-53` | `rgba(255, 255, 255, 0.64)` | `.topbar` |
| color | `--v491-color-112` | `rgba(255, 255, 255, 0.69)` | `.market46` |
| color | `--v491-color-rgba-255-255-255-0d7` | `rgba(255, 255, 255, 0.7)` | `.ico` |
| color | `--v491-color-54` | `rgba(255, 255, 255, 0.81)` | `.topbar` |
| color | `--v491-color-72` | `rgba(255, 255, 255, 0.93)` | `.nav` |
| color | `--v491-color-11` | `rgba(255, 255, 255, 0.96)` | `.topbar` |
| color | `--v491-color-rgba-39-61-83-0d063` | `rgba(39, 61, 83, 0.063)` | `.market46` |
| color | `--v491-color-transparent` | `transparent` | `.topbar` |
| color | `--v491-color-white` | `white` | `.seg .on` |
| filter | `--v491-filter-brightness-0d98` | `brightness(0.98)` | `body[data-page="0"] .page .actions .row:first-child:hover` |
| font-stack | `--v491-font-stack-1` | `-apple-system, BlinkMacSystemFont, "Helvetica Neue", Arial, Thonburi, sans-serif` | `body` |
| font-stack | `--v491-font-stack-inherit` | `inherit` | `input, select, textarea` |
| leading | `--v491-leading-1d2` | `1.2` | `h1` |
| leading | `--v491-leading-1d4` | `1.4` | `body[data-page="0"] .page .actions .row small` |
| leading | `--v491-leading-1d42` | `1.42` | `body` |
| leading | `--v491-leading-1d45` | `1.45` | `small` |
| leading | `--v491-leading-1d5` | `1.5` | `.name41` |
| leading | `--v491-leading-1d55` | `1.55` | `.hero p` |
| leading | `--v491-leading-inherit` | `inherit` | `input, select, textarea` |
| radius | `--v491-radius-0` | `0` | `Mockup style declaration` |
| radius | `--v491-radius-10px` | `10px` | `.mark` |
| radius | `--v491-radius-11px` | `11px` | `.nav button` |
| radius | `--v491-radius-12px` | `12px` | `.metrics` |
| radius | `--v491-radius-13px` | `13px` | `.inside` |
| radius | `--v491-radius-15px` | `15px` | `body[data-page="0"] .page .actions .row:first-child` |
| radius | `--v491-radius-16px` | `16px` | `.riskline` |
| radius | `--v491-radius-17px` | `17px` | `.card` |
| radius | `--v491-radius-19px` | `19px` | `.card` |
| radius | `--v491-radius-20px` | `20px` | `.mini` |
| radius | `--v491-radius-24px` | `24px` | `.pill` |
| radius | `--v491-radius-2px` | `2px` | `.mark i` |
| radius | `--v491-radius-50` | `50%` | `.ico` |
| radius | `--v491-radius-6px` | `6px` | `.side` |
| radius | `--v491-radius-7px` | `7px` | `.tag` |
| radius | `--v491-radius-8px` | `8px` | `.seg button` |
| radius | `--v491-radius-9px` | `9px` | `.due45` |
| radius | `--v491-radius-inherit` | `inherit` | `.bar i` |
| shadow | `--v491-shadow-8` | `rgba(14, 67, 122, 0.05) 0px 1px 5px` | `body[data-page="0"] .page .actions .row:first-child .circle` |
| shadow | `--v491-shadow-1` | `rgba(16, 20, 34, 0.125) 0px 1px 4px` | `.seg .on` |
| shadow | `--v491-shadow-6` | `rgba(21, 54, 94, 0.075) 0px 4px 15px` | `.riskline, .hero` |
| shadow | `--v491-shadow-7` | `rgba(255, 255, 255, 0.133) 0px 0px 0px 1px, rgba(255, 255, 255, 0.02) 0px 0px 0px 20px, rgba(255, 255, 255, 0.067) 0px 0px 0px 21px, rgba(255, 255, 255, 0.024) 0px 0px 0px 40px, rgba(255, 255, 255, 0.067) 0px 0px 0px 41px, rgba(255, 255, 255, 0.02) 0px 0px 0px 60px, rgba(255, 255, 255, 0.067) 0px 0px 0px 61px` | `.hero::after` |
| shadow | `--v491-shadow-5` | `rgba(255, 255, 255, 0.71) 0px 0px 0px 5px` | `.board .tlabel .dot` |
| shadow | `--v491-shadow-2` | `rgba(34, 56, 75, 0.035) 0px 1px 3px, rgba(32, 34, 42, 0.016) 0px 0px 0px 1px` | `.card` |
| shadow | `--v491-shadow-4` | `rgba(38, 59, 102, 0.2) 0px 3px 9px` | `.mark` |
| shadow | `--v491-shadow-3` | `rgba(39, 56, 80, 0.02) 0px 4px 16px, rgba(36, 52, 84, 0.03) 0px 1px 3px, rgba(255, 255, 255, 0.79) 0px 1px 0px inset` | `.card` |
| space | `--v491-space-14px-280` | `-14px` | `.top46 small` |
| space | `--v491-space-168px` | `-168px` | `.hero::after` |
| space | `--v491-space-93px` | `-93px` | `.hero::after` |
| space | `--v491-space-0px` | `0px` | `body` |
| space | `--v491-space-1d45vw` | `1.45vw` | `.page .riskline` |
| space | `--v491-space-100` | `100%` | `.row` |
| space | `--v491-space-10px` | `10px` | `.nav button` |
| space | `--v491-space-115px` | `115px` | `body[data-page="0"] .page .actions .row:not(:first-child)` |
| space | `--v491-space-116px` | `116px` | `.riskline .bar` |
| space | `--v491-space-117px` | `117px` | `body[data-page="0"] .page .actions .row:not(:first-child)` |
| space | `--v491-space-11px` | `11px` | `.metrics` |
| space | `--v491-space-125px` | `125px` | `.setup41 .sg41` |
| space | `--v491-space-12px` | `12px` | `.mark i:last-child` |
| space | `--v491-space-130px` | `130px` | `.page .card.hero:has(#w45) select` |
| space | `--v491-space-13px` | `13px` | `.nav button` |
| space | `--v491-space-143px` | `143px` | `body[data-page="0"] .page .actions .row:not(:first-child) .grow` |
| space | `--v491-space-145px` | `145px` | `body[data-page="0"] .page .actions .row:not(:first-child) .grow` |
| space | `--v491-space-1480px` | `1480px` | `.page` |
| space | `--v491-space-14px` | `14px` | `.seg button` |
| space | `--v491-space-15px` | `15px` | `.row` |
| space | `--v491-space-16px` | `16px` | `.mark i:nth-child(2)` |
| space | `--v491-space-17px` | `17px` | `.tile` |
| space | `--v491-space-18px` | `18px` | `.grid` |
| space | `--v491-space-18vw` | `18vw` | `body[data-page="0"] .page .actions` |
| space | `--v491-space-190px` | `190px` | `.heading small` |
| space | `--v491-space-19px` | `19px` | `.hero` |
| space | `--v491-space-1px` | `1px` | `.topbar` |
| space | `--v491-space-20px` | `20px` | `.heading` |
| space | `--v491-space-211px` | `211px` | `body[data-page="0"] .page .actions` |
| space | `--v491-space-21px` | `21px` | `body[data-page="0"] .page .actions .row:first-child svg` |
| space | `--v491-space-22px` | `22px` | `.card` |
| space | `--v491-space-23px` | `23px` | `body[data-page="0"] .page .actions .row:not(:first-child) .circle` |
| space | `--v491-space-24px` | `24px` | `.page .riskline` |
| space | `--v491-space-250px` | `250px` | `.hero::after` |
| space | `--v491-space-255px` | `255px` | `body[data-page="0"] .page .actions` |
| space | `--v491-space-25px` | `25px` | `.page` |
| space | `--v491-space-27px` | `27px` | `body[data-page="0"] .page .actions .row .circle` |
| space | `--v491-space-28px` | `28px` | `.mark` |
| space | `--v491-space-29px` | `29px` | `body[data-page="0"] .page .actions .row:first-child:not(:only-child)` |
| space | `--v491-space-2px` | `2px` | `.row:last-child` |
| space | `--v491-space-3d4` | `3.4%` | `.topbar` |
| space | `--v491-space-30` | `30%` | `body[data-page="0"] .page .actions .row:not(:first-child) .grow` |
| space | `--v491-space-30px` | `30px` | `.seg button` |
| space | `--v491-space-32` | `32%` | `body[data-page="0"] .page .actions .row:not(:first-child) .grow` |
| space | `--v491-space-32px` | `32px` | `.mark` |
| space | `--v491-space-33px` | `33px` | `.mini` |
| space | `--v491-space-342px` | `342px` | `.board > .card` |
| space | `--v491-space-34px` | `34px` | `.ico` |
| space | `--v491-space-360px` | `360px` | `.board > .card` |
| space | `--v491-space-36px` | `36px` | `Mockup style declaration` |
| space | `--v491-space-39px` | `39px` | `body[data-page] .page .heading` |
| space | `--v491-space-3px` | `3px` | `button:focus-visible` |
| space | `--v491-space-40` | `40%` | `Mockup style declaration` |
| space | `--v491-space-40px` | `40px` | `.circle` |
| space | `--v491-space-42px` | `42px` | `.nav button` |
| space | `--v491-space-44px` | `44px` | `.page .mini::after, .page .link::after, .page .seg button::after, .page .scenario::after, .topbar button::after` |
| space | `--v491-space-46px` | `46px` | `.card .row` |
| space | `--v491-space-48` | `48%` | `.right` |
| space | `--v491-space-48px` | `48px` | `.nav button` |
| space | `--v491-space-4px` | `4px` | `.mark i` |
| space | `--v491-space-50` | `50%` | `.page .mini::after, .page .link::after, .page .seg button::after, .page .scenario::after, .topbar button::after` |
| space | `--v491-space-56px` | `56px` | `.topbar` |
| space | `--v491-space-5px` | `5px` | `.pill` |
| space | `--v491-space-600px` | `600px` | `.page` |
| space | `--v491-space-66px` | `66px` | `.nav` |
| space | `--v491-space-68px` | `68px` | `.topbar` |
| space | `--v491-space-6px` | `6px` | `.seg button` |
| space | `--v491-space-74px` | `74px` | `.topbar` |
| space | `--v491-space-7px` | `7px` | `.nav button` |
| space | `--v491-space-8px` | `8px` | `.mark` |
| space | `--v491-space-92px` | `92px` | `.page` |
| space | `--v491-space-9px` | `9px` | `.flex, .between, .brand, .seg, .seg button, .nav, .nav button, .pill, .link, .ico, .tlabel, .topbar, .mini` |
| tracking | `--v491-tracking-d3px` | `-.3px` | `Mockup style declaration` |
| tracking | `--v491-tracking-0d08px` | `-0.08px` | `.stance46, .focus46 .big45` |
| tracking | `--v491-tracking-0d18px` | `-0.18px` | `.focus46 .big45, .focus46 .stance46` |
| tracking | `--v491-tracking-0d32px` | `-0.32px` | `.page .card h2` |
| tracking | `--v491-tracking-0d3px` | `-0.3px` | `.ticker` |
| tracking | `--v491-tracking-0d4px` | `-0.4px` | `.metrics b` |
| tracking | `--v491-tracking-0d5px` | `-0.5px` | `h2` |
| tracking | `--v491-tracking-0d65px` | `-0.65px` | `.brand` |
| tracking | `--v491-tracking-1d3px` | `-1.3px` | `h1` |
| tracking | `--v491-tracking-1px` | `-1px` | `h1` |
| tracking | `--v491-tracking-d3px-291` | `.3px` | `Mockup style declaration` |
| tracking | `--v491-tracking-0d3px-188` | `0.3px` | `.side` |
| tracking | `--v491-tracking-0px` | `0px` | `.tag` |
| type | `--v491-type-10px` | `10px` | `.setup41 .side` |
| type | `--v491-type-11d5px` | `11.5px` | `.focus46 .big45, .focus46 .stance46` |
| type | `--v491-type-11px` | `11px` | `.nav button` |
| type | `--v491-type-12d5px` | `12.5px` | `.hdr45 small` |
| type | `--v491-type-12px` | `12px` | `.tag` |
| type | `--v491-type-13d5px` | `13.5px` | `.page .actions .row, .page .board .row` |
| type | `--v491-type-13px` | `13px` | `small, .small` |
| type | `--v491-type-14px` | `14px` | `.nav button` |
| type | `--v491-type-15px` | `15px` | `body` |
| type | `--v491-type-16px` | `16px` | `h3` |
| type | `--v491-type-17px` | `17px` | `.brand` |
| type | `--v491-type-18px` | `18px` | `.ticker` |
| type | `--v491-type-19px` | `19px` | `h2` |
| type | `--v491-type-20px` | `20px` | `.brand` |
| type | `--v491-type-21px` | `21px` | `.page .card.hero:has(#w45) .key` |
| type | `--v491-type-22px` | `22px` | `.key` |
| type | `--v491-type-23px` | `23px` | `.page .heading:has(.top46) h1` |
| type | `--v491-type-27px` | `27px` | `.page .heading:has(.top46) h1` |
| type | `--v491-type-28px` | `28px` | `h1` |
| type | `--v491-type-29px` | `29px` | `h1` |
| type | `--v491-type-34px` | `34px` | `h1` |
| type | `--v491-type-35px` | `35px` | `h1` |
| weight | `--v491-weight-400` | `400` | `small, .small` |
| weight | `--v491-weight-500` | `500` | `.nav button` |
| weight | `--v491-weight-550` | `550` | `.pill, .mini, .ico, .link` |
| weight | `--v491-weight-600` | `600` | `b, strong, h2, h3` |
| weight | `--v491-weight-650` | `650` | `.ticker` |
| weight | `--v491-weight-690` | `690` | `.brand` |
| weight | `--v491-weight-700` | `700` | `h1` |
| weight | `--v491-weight-750` | `750` | `.side` |
| weight | `--v491-weight-inherit` | `inherit` | `input, select, textarea` |
| weight | `--v491-weight-normal` | `normal` | `body` |

## Shared page tokens

The all-pages pass reuses the Today mockup tokens and adds scoped values from these source components in the V4.9.1 style blocks. The earlier Today-only capture numbers above are historical.

| Page | Source components |
| --- | --- |
| Plan | Type, card rhythm, lane, strategy tab, and primary action values from `.heading`, `.plan47`, `.lane47`, `.tabs`, and `.pill` |
| Flow | Gradient and radius from `.tape`, chart sizes from `.graph33`, utility styles from `.mini` |
| Watch | Desktop layout from `.ideasGrid`, scenario colours and radius from `.scenarioBox`, fixed labels from the Ideas and strategy navigation |
| Journal | Review green and gradient from `.reviewhero`, main grid and types from `.g2` and the Journal heading |
| Port | Summary gradient and ring accents from `.strip`, holding/risk columns from Port `.g2` |

## Job 7 application

Daily uses existing 28px bottom gutter and 8px row padding at desktop; Market and To do are present. The mobile week meter uses existing 3px height / 2px spacing. Weekend rows use existing 48px minimum height; Stop review uses the existing 46px summary target. The 44px invisible minimum hit area is an accessibility requirement, not a new visual token. No new color or type token introduced.
