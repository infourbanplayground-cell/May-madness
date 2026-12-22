// FORTS plan as Word files, English and Arabic (owner, 22 Dec 2026: the online doc would not open).
//   node brand/themes-vol11/forts/plan-docx.js <out dir>      FONT_AR=<font> for a PDF made on this machine
const fs = require('fs'), path = require('path'), D = require('docx'); const HERE = __dirname, OUT = process.argv[2];
const EN = { rtl: false, file: 'FORTS-plan-English.docx', title: 'FORTS', sub: 'Ramadan 2027 season plan, for discussion. 22 December 2026', body: [
 ['p', 'FORTS is a nine-night Ramadan season where four houses fight over a map of Oman. Players sign up in pairs, pay 9 OMR a night, and can partner anyone from any house. Every win earns points for the player and land for their house.'],
 ['p', '**With every place filled, the season leaves about 2,070 OMR after prizes and before staff.** The same court hours booked out would bring about 1,170 OMR.'],
 ['h', 'What is agreed and what is not'],
 ['t', [30, 70], [['Topic', 'Where it stands'], ['Price', '**Agreed:** 9 OMR a night, paid per session'], ['Partners', '**Agreed:** anyone, from any house'], ['Matches', '**Agreed:** 3 to 6 per pair, with knockouts'], ['Match length', 'Proposed: 20 minutes, on one clock'], ['Dates', 'Proposed: 6 to 26 February 2027'], ['Prizes', 'Proposed: about 520 OMR in total'], ['Strategy', 'Proposed: target vote, fort powers, secret bet'], ['Sponsors', 'Open: one per house, at a price to agree']]],
 ['h', 'How one night works'],
 ['p', '32 players in 16 pairs, on 4 courts, for about three and a half hours. **Win 2 of your first 3 matches and you are through.**'],
 ['n', ['**First three matches.** Everyone plays. The first is drawn at random, then winners meet winners and losers meet losers.', '**Quarter-finals.** Exactly 8 pairs finish with 2 or more wins, so nobody waits on game difference.', '**Semi-finals.** Four pairs are left.', '**Final.** One court, with everyone watching. The champions win the night\'s vouchers.']],
 ['p', 'Every pair plays at least 3 matches and at most 6. Matches run for 20 minutes on one clock, with 3 minutes to change over. If it is level at the buzzer, one last point decides it.'],
 ['h', 'Houses and land'],
 ['p', 'Every player belongs to one house all season: Nizwa, Bahla, Jabrin or Nakhal. Partners change, houses don\'t. If a Nizwa player and a Bahla player win together, each scores 3 points for their own house.'],
 ['b', ['**House score:** the average points per player that night, so a bigger house has no advantage.', '**Land:** the best house takes 3 pieces and the second takes 1. A house needs at least 4 players that night to take any.', '**The map:** 52 pieces of Oman. Each house starts with its home fort, which can never be taken.', '**Size:** houses have no limit, and friends can join together.', '**Winner:** the house holding the most land after the last night.']],
 ['i', ['ft-map', 'ft-home'], 'Mock-ups: the map on the big screen, and a player\'s phone. The results are made up.'],
 ['h', 'Strategy'],
 ['p', 'Three moves give players decisions to make before and during the night. **Strategy only moves land.** A player\'s own points and prizes come only from winning matches.'],
 ['s', '1. Target vote'],
 ['p', 'Each house votes on its phones by 5 PM for the land it wants to attack. It also picks one piece of its own land to guard.'],
 ['b', ['The best house takes its target and two more pieces next to its land.', 'The second house takes its target only.', 'If the owner guarded that land, the second house gets nothing. Only the best house can break a guard.']],
 ['s', '2. Fort powers'],
 ['p', 'Some forts come with a card. Hold the fort and the card is yours. Each card works once.'],
 ['t', [24, 18, 58], [['Card', 'Fort', 'What it does'], ['The shield', 'Izki', 'One of your forts cannot be taken that night'], ['The raid', 'Sinaw', 'Come second and still take two pieces of land'], ['The dhow', 'Sur', 'Attack anywhere on the coast, not only next door'], ['The lookout', 'Khasab', 'See one house\'s vote before it closes']]],
 ['i', ['ft-vote', 'ft-powers'], 'Mock-ups: the target vote and the fort powers. The votes are made up.'],
 ['s', '3. Secret bet'],
 ['p', 'Before play starts, each pair secretly picks one of its first three matches to count double for its houses. The big screen shows the bet only after the match is played.'],
 ['b', ['**Win it:** each of the pair\'s houses gets 3 extra points.', '**Lose it:** the extra points go to the houses of the pair that beat them.']],
 ['i', ['ft-bet', 'ft-reveal'], 'Mock-ups: placing the bet, and the big screen when it pays off. The result is made up.'],
 ['h', 'Season dates'],
 ['p', 'Ramadan is expected to start around Monday 8 February, and the moon sighting could move it by a day. The nine nights finish before the last ten nights of Ramadan.'],
 ['t', [20, 45, 35], [['Part', 'Nights', 'Start'], ['Opening', 'Sat 6 Feb', '5:30 PM, before Ramadan'], ['Week 1', 'Wed 10, Sat 13, Mon 15 Feb', 'After Taraweeh'], ['Week 2', 'Wed 17, Sat 20, Mon 22 Feb', 'After Taraweeh'], ['Finale', 'Wed 24, Fri 26 Feb', 'After Taraweeh. The last night pays double land']]],
 ['p', 'The season could end with one last match for the capital, between the best pairs of the two leading houses. UPRISING would skip Friday 26 February.'],
 ['h', 'Price and prizes'],
 ['p', 'Players pay 9 OMR a session when they book. After noon on the day, they only get it back if someone else takes the place.'],
 ['t', [26, 56, 18], [['Prize', 'Who gets it', 'OMR'], ['Winning house', 'A 9 OMR session voucher for each member who played 4 nights or more, up to 200 in total', 'about 180'], ['Night\'s champions', 'A 9 OMR voucher each, every night', '162'], ['Top three players', '60, 40 and 20, on each player\'s best 5 nights', '120'], ['Best player in each house', 'A 15 OMR voucher', '60'], ['**Total**', '', '**about 520**']]],
 ['p', 'Vouchers are valid the season after Ramadan, so they bring players back. The winning house also gets a trophy with its name on it, the final map on the club wall and first choice of places next season.'],
 ['h', 'The money'],
 ['t', [72, 28], [['Nine nights, all 32 places filled', 'OMR'], ['Entry', '2,592'], ['Prizes', 'about 520'], ['**Left before staff**', '**about 2,070**'], ['Same court hours booked at 10 OMR', 'about 1,170']]],
 ['p', 'FORTS matches normal bookings at about 21 players a night. Four house sponsors at 200 OMR each would add 800. That price is a guess.'],
 ['h', 'Questions to discuss'],
 ['b', ['**Price:** Heist gives the same 3 to 6 matches for 7 OMR. Are the houses, the map and the Ramadan nights worth the extra 2?', '**Strategy:** do all three moves start on night one, or come in one at a time?', '**Joining a house:** do players choose, get drafted by captains, or get placed by the club?', '**Late finish:** a night that starts at 9:15 PM ends around 12:45 AM. Is that fine?', '**House loyalty:** if you can play with anyone, how do we stop the house feeling like a badge?', '**Sponsors:** who could take a house, and at what price?', '**App:** the map, the vote, the cards and the bets need to be built and tested before 6 February.']]] };
const AR = { rtl: true, file: 'FORTS-plan-Arabic.docx', title: 'الحصون (FORTS)', sub: 'خطة موسم رمضان 2027، للنقاش. 22 ديسمبر 2026', body: [
 ['p', 'الحصون موسم رمضاني من تسع ليالٍ، تتنافس فيه أربعة بيوت على خريطة عُمان. يسجّل اللاعبون أزواجًا، ويدفع كل لاعب 9 ريالات عن الليلة، ويمكنه اللعب مع أي شريك من أي بيت. كل فوز يمنح اللاعب نقاطًا ويقرّب بيته من كسب الأرض.'],
 ['p', '**إذا امتلأت كل الأماكن، يبقى من الموسم حوالي 2,070 ريالًا بعد الجوائز وقبل أجور الموظفين.** أما تأجير ساعات الملاعب نفسها فيحقق حوالي 1,170 ريالًا.'],
 ['h', 'ما اتُّفق عليه وما لم يُحسم'],
 ['t', [30, 70], [['الموضوع', 'الوضع الحالي'], ['السعر', '**متفق عليه:** 9 ريالات لليلة، والدفع لكل جلسة'], ['الشركاء', '**متفق عليه:** أي لاعب من أي بيت'], ['المباريات', '**متفق عليه:** من 3 إلى 6 لكل زوج، مع أدوار إقصائية'], ['مدة المباراة', 'مقترح: 20 دقيقة على ساعة واحدة للجميع'], ['التواريخ', 'مقترح: من 6 إلى 26 فبراير 2027'], ['الجوائز', 'مقترح: حوالي 520 ريالًا في المجموع'], ['الاستراتيجية', 'مقترح: التصويت على الهدف، وقوى الحصون، والرهان السري'], ['الرعاة', 'لم يُحسم: راعٍ لكل بيت، بسعر يُتفق عليه']]],
 ['h', 'كيف تسير الليلة'],
 ['p', '32 لاعبًا في 16 زوجًا على 4 ملاعب، لمدة ثلاث ساعات ونصف تقريبًا. **افز بمباراتين من أول ثلاث وستتأهل.**'],
 ['n', ['**أول ثلاث مباريات.** الجميع يلعب. الأولى بالقرعة، ثم يواجه الفائز فائزًا والخاسر خاسرًا.', '**ربع النهائي.** ثمانية أزواج بالضبط يحققون فوزين أو أكثر، فلا أحد ينتظر فارق الأشواط.', '**نصف النهائي.** يبقى أربعة أزواج.', '**النهائي.** ملعب واحد والجميع يشاهد. يحصل البطلان على قسائم الليلة.']],
 ['p', 'يلعب كل زوج 3 مباريات على الأقل و6 على الأكثر. مدة المباراة 20 دقيقة على ساعة واحدة للجميع، مع 3 دقائق للتبديل. وإذا تعادل الفريقان عند الصافرة، تحسمها نقطة أخيرة واحدة.'],
 ['h', 'البيوت والأرض'],
 ['p', 'ينتمي كل لاعب إلى بيت واحد طوال الموسم: نزوى أو بهلاء أو جبرين أو نخل. الشريك يتغير، والبيت لا يتغير. إذا فاز لاعب من نزوى مع لاعب من بهلاء، يحصل كل منهما على 3 نقاط لبيته.'],
 ['b', ['**نتيجة البيت:** متوسط نقاط لاعبيه في تلك الليلة، فلا أفضلية للبيت الأكبر.', '**الأرض:** أفضل بيت يأخذ 3 قطع، والثاني يأخذ قطعة واحدة. يحتاج البيت إلى 4 لاعبين على الأقل في تلك الليلة ليأخذ أي أرض.', '**الخريطة:** 52 قطعة من عُمان. يبدأ كل بيت بحصنه الرئيسي، ولا يمكن لأحد أخذه.', '**الحجم:** لا حد لعدد أعضاء البيت، ويمكن للأصدقاء الانضمام معًا.', '**الفائز:** البيت الذي يملك أكبر عدد من القطع بعد الليلة الأخيرة.']],
 ['i', ['ft-map', 'ft-home'], 'تصاميم أولية: الخريطة على الشاشة الكبيرة، وهاتف اللاعب. النتائج غير حقيقية.'],
 ['h', 'الاستراتيجية'],
 ['p', 'ثلاث خطوات تجعل اللاعبين يتخذون قرارات قبل الليلة وخلالها. **الاستراتيجية تؤثر على الأرض فقط.** نقاط اللاعب وجوائزه تأتي من الفوز بالمباريات وحده.'],
 ['s', '1. التصويت على الهدف'],
 ['p', 'يصوّت كل بيت من هواتف أعضائه قبل الساعة 5 مساءً على الأرض التي يريد مهاجمتها. ويختار أيضًا قطعة واحدة من أرضه ليحرسها.'],
 ['b', ['أفضل بيت يأخذ هدفه وقطعتين إضافيتين مجاورتين لأرضه.', 'البيت الثاني يأخذ هدفه فقط.', 'إذا كان صاحب الأرض يحرسها، لا يحصل البيت الثاني على شيء. أفضل بيت وحده يستطيع كسر الحراسة.']],
 ['s', '2. قوى الحصون'],
 ['p', 'بعض الحصون تأتي مع بطاقة. إذا ملكت الحصن فالبطاقة لك. تُستخدم كل بطاقة مرة واحدة.'],
 ['t', [24, 18, 58], [['البطاقة', 'الحصن', 'ماذا تفعل'], ['الدرع', 'إزكي', 'أحد حصونك لا يمكن أخذه في تلك الليلة'], ['الغارة', 'سناو', 'تأخذ قطعتين حتى لو جاء بيتك ثانيًا'], ['السفينة', 'صور', 'تهاجم أي مكان على الساحل، وليس المجاور فقط'], ['برج المراقبة', 'خصب', 'ترى تصويت بيت واحد قبل إغلاقه']]],
 ['i', ['ft-vote', 'ft-powers'], 'تصاميم أولية: التصويت على الهدف وقوى الحصون. الأصوات غير حقيقية.'],
 ['s', '3. الرهان السري'],
 ['p', 'قبل بداية اللعب، يختار كل زوج سرًّا واحدة من أول ثلاث مباريات لتُحسب مضاعفة لبيتيهما. لا تعرض الشاشة الكبيرة الاختيار إلا بعد انتهاء المباراة. الرهان على النقاط فقط ولا يدخل فيه أي مال.'],
 ['b', ['**عند الفوز:** يحصل بيت كل لاعب من الزوج على 3 نقاط إضافية.', '**عند الخسارة:** تذهب النقاط الإضافية إلى بيتي الزوج الفائز.']],
 ['i', ['ft-bet', 'ft-reveal'], 'تصاميم أولية: اختيار الرهان، والشاشة الكبيرة عند نجاحه. النتيجة غير حقيقية.'],
 ['h', 'تواريخ الموسم'],
 ['p', 'من المتوقع أن يبدأ رمضان قرابة يوم الاثنين 8 فبراير، وقد تغيّره رؤية الهلال بيوم. تنتهي الليالي التسع قبل العشر الأواخر.'],
 ['t', [20, 45, 35], [['المرحلة', 'الليالي', 'البداية'], ['الافتتاح', 'السبت 6 فبراير', '5:30 مساءً، قبل رمضان'], ['الأسبوع الأول', 'الأربعاء 10، السبت 13، الاثنين 15 فبراير', 'بعد التراويح'], ['الأسبوع الثاني', 'الأربعاء 17، السبت 20، الاثنين 22 فبراير', 'بعد التراويح'], ['الختام', 'الأربعاء 24، الجمعة 26 فبراير', 'بعد التراويح. الأرض مضاعفة في الليلة الأخيرة']]],
 ['p', 'يمكن أن ينتهي الموسم بمباراة أخيرة على العاصمة، بين أفضل زوجين من البيتين المتصدرين. وتتوقف UPRISING يوم الجمعة 26 فبراير.'],
 ['h', 'السعر والجوائز'],
 ['p', 'يدفع اللاعب 9 ريالات عن الجلسة عند الحجز. بعد ظهر يوم اللعب، لا يُعاد المبلغ إلا إذا أخذ لاعب آخر المكان.'],
 ['t', [26, 56, 18], [['الجائزة', 'لمن', 'ريال'], ['البيت الفائز', 'قسيمة جلسة بقيمة 9 ريالات لكل عضو لعب 4 ليالٍ أو أكثر، بحد أقصى 200 في المجموع', 'حوالي 180'], ['بطلا الليلة', 'قسيمة بقيمة 9 ريالات لكل منهما، كل ليلة', '162'], ['أفضل ثلاثة لاعبين', '60 للأول و40 للثاني و20 للثالث، على أفضل 5 ليالٍ لكل لاعب', '120'], ['أفضل لاعب في كل بيت', 'قسيمة بقيمة 15 ريالًا', '60'], ['**المجموع**', '', '**حوالي 520**']]],
 ['p', 'القسائم صالحة في الموسم الذي يلي رمضان، فيعود اللاعبون للعب. ويحصل البيت الفائز أيضًا على كأس يحمل اسمه، والخريطة النهائية على جدار النادي، وأولوية الحجز في الموسم التالي.'],
 ['h', 'الحسابات'],
 ['t', [72, 28], [['تسع ليالٍ مع امتلاء الأماكن الـ32', 'ريال'], ['رسوم الدخول', '2,592'], ['الجوائز', 'حوالي 520'], ['**المتبقي قبل أجور الموظفين**', '**حوالي 2,070**'], ['تأجير ساعات الملاعب نفسها بسعر 10 ريالات', 'حوالي 1,170']]],
 ['p', 'يتساوى دخل الموسم مع الحجوزات العادية عند حوالي 21 لاعبًا في الليلة. وأربعة رعاة بمبلغ 200 ريال لكل بيت يضيفون 800 ريال. هذا السعر تقديري.'],
 ['h', 'أسئلة للنقاش'],
 ['b', ['**السعر:** يقدم Muscat Heist نفس العدد من المباريات، من 3 إلى 6، بسعر 7 ريالات. هل تستحق البيوت والخريطة وليالي رمضان ريالين إضافيين؟', '**الاستراتيجية:** هل تبدأ الخطوات الثلاث من الليلة الأولى، أم تُضاف واحدة تلو الأخرى؟', '**الانضمام إلى بيت:** هل يختار اللاعب بيته، أم يختاره قائد البيت، أم يوزّع النادي اللاعبين؟', '**وقت الانتهاء:** الليلة التي تبدأ الساعة 9:15 مساءً تنتهي قرابة 12:45 صباحًا. هل هذا مناسب؟', '**الولاء للبيت:** إذا كان اللعب ممكنًا مع أي لاعب، كيف نجعل البيت أكثر من مجرد شعار؟', '**الرعاة:** من يمكنه رعاية بيت، وبأي سعر؟', '**التطبيق:** يجب بناء الخريطة والتصويت والبطاقات والرهان وتجربتها قبل 6 فبراير.']]] };
EN.body.find(b => b[0] === 'p' && b[1].startsWith('Before play starts'))[1] += ' The bet is for points only, never money.';

function make(L) {
  const font = L.rtl ? (process.env.FONT_AR || 'Arial') : 'Arial', W = 9638, F = { ascii: font, hAnsi: font, cs: font, eastAsia: font };
  const runs = (s, o = {}) => s.split('**').map((x, i) => x && new D.TextRun({ text: x, bold: i % 2 === 1 || o.bold, color: o.color, size: o.size, italics: o.italics, font: F, rightToLeft: L.rtl })).filter(Boolean);
  const P = (s, o = {}) => new D.Paragraph({ children: runs(s, o), bidirectional: L.rtl, alignment: o.align || D.AlignmentType.START, spacing: { before: o.before || 0, after: o.after ?? 140, line: 300 }, heading: o.heading, numbering: o.numbering, keepNext: o.keepNext, keepLines: true });
  const none = { style: D.BorderStyle.NONE, size: 0, color: 'FFFFFF' }, line = { style: D.BorderStyle.SINGLE, size: 4, color: 'D8CDB4' }; let num = 0; const out = [P(L.title, { heading: D.HeadingLevel.TITLE, after: 60 }), P(L.sub, { color: '6B5A3E', after: 260 })];
  for (const b of L.body) {
    if (b[0] === 'p') out.push(P(b[1])); if (b[0] === 'h') out.push(P(b[1], { heading: D.HeadingLevel.HEADING_1, before: 320, after: 120 })); if (b[0] === 's') out.push(P(b[1], { heading: D.HeadingLevel.HEADING_2, before: 200, after: 80 }));
    if (b[0] === 'b' || b[0] === 'n') { num++; b[1].forEach(x => out.push(P(x, { after: 90, numbering: { reference: b[0] === 'b' ? 'bul' : 'num', level: 0 } }))); out.push(new D.Paragraph({ children: [], spacing: { after: 40, line: 120 } })); }
    if (b[0] === 't') { const cw = b[1].map(p => Math.round(W * p / 100)); cw[cw.length - 1] += W - cw.reduce((a, c) => a + c, 0);
      out.push(new D.Table({ width: { size: W, type: D.WidthType.DXA }, columnWidths: cw, visuallyRightToLeft: L.rtl, borders: { top: line, bottom: line, left: none, right: none, insideHorizontal: line, insideVertical: none }, rows: b[2].map((r, i) => new D.TableRow({ cantSplit: true, tableHeader: i === 0, children: r.map((c, j) => new D.TableCell({ width: { size: cw[j], type: D.WidthType.DXA }, margins: { top: 90, bottom: 90, left: 120, right: 120 }, shading: i === 0 ? { type: D.ShadingType.CLEAR, fill: '16323A', color: 'auto' } : undefined, children: [P(c, { after: 0, bold: i === 0, color: i === 0 ? 'FFF4DC' : undefined, keepNext: i < b[2].length - 1 })] })) })) }), new D.Paragraph({ children: [], spacing: { after: 100, line: 160 } })); }
    if (b[0] === 'i') { const im = n => new D.ImageRun({ type: 'jpg', data: fs.readFileSync(path.join(process.env.IMG, n + '.jpg')), transformation: { width: 292, height: 519 }, altText: { title: n, description: b[2], name: n } }); const c = b[1].map(n => new D.TableCell({ width: { size: W / 2, type: D.WidthType.DXA }, margins: { top: 60, bottom: 60, left: 60, right: 60 }, children: [new D.Paragraph({ alignment: D.AlignmentType.CENTER, keepNext: true, children: [im(n)] })] }));
      out.push(new D.Table({ width: { size: W, type: D.WidthType.DXA }, columnWidths: [W / 2, W / 2], visuallyRightToLeft: L.rtl, borders: { top: none, bottom: none, left: none, right: none, insideHorizontal: none, insideVertical: none }, rows: [new D.TableRow({ cantSplit: true, children: c })] }), P(b[2], { size: 19, color: '6B5A3E', align: D.AlignmentType.CENTER, before: 60, after: 200 })); }
  }
  const hd = (size, color) => ({ run: { font: F, size, bold: true, color }, paragraph: { spacing: { before: 0, after: 0 }, keepNext: true } }), lv = (format, text) => [{ level: 0, format, text, alignment: D.AlignmentType.START, style: { paragraph: { indent: { start: 460, hanging: 320 } }, run: { font: F, bold: format === D.LevelFormat.DECIMAL, color: 'A8641A' } } }];
  const doc = new D.Document({ title: L.title, creator: 'Urban Playground', styles: { default: { document: { run: { font: F, size: 23 } }, title: hd(64, '16323A'), heading1: hd(34, 'A8371F'), heading2: hd(27, '16323A') } }, numbering: { config: [{ reference: 'bul', levels: lv(D.LevelFormat.BULLET, '\u2022') }, { reference: 'num', levels: lv(D.LevelFormat.DECIMAL, '%1.') }] },
    sections: [{ properties: { page: { size: { width: 11906, height: 16838 }, margin: { top: 1134, bottom: 1134, left: 1134, right: 1134 } } }, footers: { default: new D.Footer({ children: [new D.Paragraph({ alignment: D.AlignmentType.CENTER, children: [new D.TextRun({ children: ['Urban Playground  \u00b7  ', D.PageNumber.CURRENT], size: 18, color: '8A7B60', font: F })] })] }) }, children: out }] });
  return D.Packer.toBuffer(doc).then(x => fs.writeFileSync(path.join(OUT, L.file), x));
}
Promise.all([make(EN), make(AR)]).then(() => console.log('wrote', OUT));
