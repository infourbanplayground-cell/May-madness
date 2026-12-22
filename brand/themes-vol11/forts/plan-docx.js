// FORTS plan as Word files, English and Arabic (owner, 22 Dec 2026: the online doc would not open).
//   node brand/themes-vol11/forts/plan-docx.js <out dir>      FONT_AR=<font> for a PDF made on this machine
const fs = require('fs'), path = require('path'), D = require('docx'); const HERE = __dirname, OUT = process.argv[2];
const EN = { rtl: false, file: 'FORTS-format-English.docx', title: 'FORTS', sub: 'Ramadan 2027, the format for discussion. 22 December 2026', body: [
 ['p', 'FORTS is one war that lasts the whole of Ramadan. Four houses fight over a map of Oman across 11 nights. Players sign up in pairs and can partner anyone from any house. Every win earns points for the player and helps their house take land.'],
 ['p', '**The land builds up all month.** What a house takes stays on the map for the next night, and nothing resets. The house with the most land after the last night wins.'],
 ['h', 'The month'],
 ['p', 'Each week adds one new thing, so players learn as they go and the season keeps changing.'],
 ['t', [22, 34, 44], [['Stage', 'Nights', 'What is new'], ['**Draft night**', 'Wed 3 Feb', 'Captains pick their houses, after the HEADLINERS final'], ['**Opening**', 'Sat 6 Feb', 'The first battle. First land is taken'], ['**Week 1: Claim**', 'Wed 10, Sat 13, Mon 15 Feb', 'The target vote starts. Most land is still empty'], ['**Week 2: Raid**', 'Wed 17, Sat 20, Mon 22 Feb', 'Fort powers start. Houses take land from each other'], ['**Week 3: Siege**', 'Wed 24, Fri 26 Feb', 'The secret bet starts'], ['**Week 4: Last stand**', 'Mon 1 Mar', 'One night only, in the last ten nights'], ['**Finale**', 'Sat 6 Mar', 'Double land, then one match for the capital']]],
 ['p', 'The opening is before Ramadan, at 5:30 PM. All other nights start after Taraweeh. Ramadan is expected to start around Monday 8 February, and the moon sighting could move it by a day.'],
 ['h', 'How one night works'],
 ['p', '32 players in 16 pairs, on 4 courts, for about three and a half hours. **Win 2 of your first 3 matches and you are through.**'],
 ['n', ['**First three matches.** Everyone plays. The first is drawn at random, then winners meet winners and losers meet losers.', '**Quarter-finals.** Exactly 8 pairs finish with 2 or more wins, so nobody waits on game difference.', '**Semi-finals.** Four pairs are left.', '**Final.** One court, with everyone watching.']],
 ['p', 'Every pair plays at least 3 matches and at most 6. Matches run for 20 minutes on one clock, with 3 minutes to change over. If it is level at the buzzer, one last point decides it.'],
 ['h', 'Houses and land'],
 ['p', 'Every player belongs to one house all month: Nizwa, Bahla, Jabrin or Nakhal. Partners change, houses don\'t. If a Nizwa player and a Bahla player win together, each scores 3 points for their own house.'],
 ['t', [50, 50], [['Resets every night', 'Builds up all month'], ['**The house score.** The average points per player that night, so a bigger house has no advantage', '**The land.** Every piece stays yours until another house takes it'], ['**The draw.** New partners, new opponents', '**Your own points.** Your best 5 nights count for the top three']]],
 ['b', ['**Taking land:** the best house of the night takes 3 pieces and the second takes 1. A house needs at least 4 players that night to take any.', '**Losing land:** a piece taken from another house comes off their total and goes onto yours.', '**The map:** 52 pieces of Oman. Each house starts with its home fort, which can never be taken.', '**Size:** houses have no limit, and friends can join together. Players come on the nights they want.']],
 ['s', 'Example of one night'],
 ['t', [52, 24, 24], [['', 'Nizwa', 'Nakhal'], ['Before the night', '8', '9'], ['Nizwa win the night and take 3: one from Nakhal, two empty', '**11**', '**8**']]],
 ['i', ['ft-map', 'ft-home'], 'Mock-ups: the map on the big screen, and a player\'s phone. The results are made up.'],
 ['h', 'Captains and the draft'],
 ['p', 'Each house has a captain and a vice-captain. The club chooses them: people who come almost every night and keep their house talking, not simply the four best players.'],
 ['s', 'What a captain does'],
 ['b', ['Picks players in the draft.', 'Gets the house to vote, and decides if the vote is tied.', 'Chooses when to use a fort power.', 'Names the pair for the capital match in the finale.']],
 ['p', 'Captains don\'t choose who plays each night. Anyone can sign up with any partner.'],
 ['s', 'How the draft works'],
 ['n', ['**Players sign up** by Tuesday 2 February.', '**The club sorts them into four levels,** using their points from Heist and HEADLINERS.', '**The first pick is drawn at random.**', '**Captains pick one player each, level by level.** The order reverses every round: 1-2-3-4, then 4-3-2-1. Every house gets the same mix of strong and new players.', '**The last level is drawn at random,** so nobody is left standing at the end.']],
 ['b', ['**Friends** can ask to stay together. They count as two picks.', '**Players who join later** go to the house with the fewest active players. Captains can\'t choose them, so nobody can bring in a star halfway through.']],
 ['i', ['ft-houses', 'ft-draft'], 'Mock-ups: the four houses, and draft night on the big screen. The picks are made up.'],
 ['h', 'Keeping it close'],
 ['p', 'A month is long, so no house should be out of it early.'],
 ['b', ['**Attack the leader:** they go down while you go up.', '**Last place sees more:** the other houses close their votes at 5 PM. The house in last place sees their targets, then votes by 5:30.', '**The finale pays double:** the best house takes 6 pieces and the second takes 2.', '**The capital:** nobody can take Muscat until the finale. The two leading houses each send their best pair for one last match, and the winner takes it.']],
 ['h', 'Strategy'],
 ['p', 'Three moves give players decisions to make before and during the night. **Strategy only moves land.** A player\'s own points come only from winning matches.'],
 ['s', '1. Target vote, from week 1'],
 ['p', 'Each house votes on its phones for the land it wants to attack. It also picks one piece of its own land to guard.'],
 ['b', ['The best house takes its target and two more pieces next to its land.', 'The second house takes its target only.', 'If the owner guarded that land, the second house gets nothing. Only the best house can break a guard.']],
 ['s', '2. Fort powers, from week 2'],
 ['p', 'Some forts come with a card. Hold the fort and the card is yours. Each card works once.'],
 ['t', [24, 18, 58], [['Card', 'Fort', 'What it does'], ['The shield', 'Izki', 'One of your forts cannot be taken that night'], ['The raid', 'Sinaw', 'Come second and still take two pieces of land'], ['The dhow', 'Sur', 'Attack anywhere on the coast, not only next door'], ['The lookout', 'Khasab', 'See one house\'s vote before it closes']]],
 ['i', ['ft-vote', 'ft-powers'], 'Mock-ups: the target vote and the fort powers. The votes are made up.'],
 ['s', '3. Secret bet, from week 3'],
 ['p', 'Before play starts, each pair secretly picks one of its first three matches to count double for its houses. The big screen shows the bet only after the match is played. The bet is for points only, never money.'],
 ['b', ['**Win it:** each of the pair\'s houses gets 3 extra points.', '**Lose it:** the extra points go to the houses of the pair that beat them.']],
 ['i', ['ft-bet', 'ft-reveal'], 'Mock-ups: placing the bet, and the big screen when it pays off. The result is made up.'],
 ['h', 'What they play for'],
 ['b', ['**The winning house:** a trophy with its name on it, the final map on the club wall, and a prize for members who played 4 nights or more.', '**The top three players** of the month.', '**The best player in each house,** so even last place has something to win.', '**The champions** of each night.']],
 ['h', 'Questions to discuss'],
 ['b', ['**Length:** is 11 nights over the month right, and should we play at all in the last ten nights?', '**Strategy:** is one new move a week the right pace?', '**Captains:** who should the four captains be?', '**Last place:** is seeing the other targets first a fair way to help them?', '**Late finish:** a night that starts at 9:15 PM ends around 12:45 AM. Is that fine?', '**House loyalty:** if you can play with anyone, how do we stop the house feeling like a badge?']]] };
const AR = { rtl: true, file: 'FORTS-format-Arabic.docx', title: 'الحصون (FORTS)', sub: 'رمضان 2027، نظام اللعب للنقاش. 22 ديسمبر 2026', body: [
 ['p', 'الحصون معركة واحدة تستمر طوال شهر رمضان. تتنافس أربعة بيوت على خريطة عُمان في 11 ليلة. يسجّل اللاعبون أزواجًا، ويمكن لكل لاعب اللعب مع أي شريك من أي بيت. كل فوز يمنح اللاعب نقاطًا ويساعد بيته على أخذ الأرض.'],
 ['p', '**الأرض تتراكم طوال الشهر.** ما يأخذه البيت يبقى على الخريطة في الليلة التالية، ولا شيء يبدأ من الصفر. الفائز هو البيت الذي يملك أكبر عدد من القطع بعد الليلة الأخيرة.'],
 ['h', 'مراحل الشهر'],
 ['p', 'كل أسبوع يضيف شيئًا جديدًا واحدًا، فيتعلم اللاعبون خطوة بخطوة ويبقى الموسم متجددًا.'],
 ['t', [22, 34, 44], [['المرحلة', 'الليالي', 'الجديد'], ['**ليلة الاختيار**', 'الأربعاء 3 فبراير', 'يختار القادة لاعبي بيوتهم، بعد نهائي HEADLINERS'], ['**الافتتاح**', 'السبت 6 فبراير', 'أول معركة، وتؤخذ أول الأراضي'], ['**الأسبوع 1: التوسّع**', 'الأربعاء 10، السبت 13، الاثنين 15 فبراير', 'يبدأ التصويت على الهدف، ومعظم الأرض لا تزال خالية'], ['**الأسبوع 2: الغارات**', 'الأربعاء 17، السبت 20، الاثنين 22 فبراير', 'تبدأ قوى الحصون، وتأخذ البيوت الأرض بعضها من بعض'], ['**الأسبوع 3: الحصار**', 'الأربعاء 24، الجمعة 26 فبراير', 'يبدأ الرهان السري'], ['**الأسبوع 4: الصمود الأخير**', 'الاثنين 1 مارس', 'ليلة واحدة فقط، لأنها في العشر الأواخر'], ['**الختام**', 'السبت 6 مارس', 'الأرض مضاعفة، ثم مباراة واحدة على العاصمة']]],
 ['p', 'الافتتاح قبل رمضان، الساعة 5:30 مساءً. وتبدأ كل الليالي الأخرى بعد التراويح. من المتوقع أن يبدأ رمضان قرابة يوم الاثنين 8 فبراير، وقد تغيّره رؤية الهلال بيوم.'],
 ['h', 'كيف تسير الليلة'],
 ['p', '32 لاعبًا في 16 زوجًا على 4 ملاعب، لمدة ثلاث ساعات ونصف تقريبًا. **افز بمباراتين من أول ثلاث وستتأهل.**'],
 ['n', ['**أول ثلاث مباريات.** الجميع يلعب. الأولى بالقرعة، ثم يواجه الفائز فائزًا والخاسر خاسرًا.', '**ربع النهائي.** ثمانية أزواج بالضبط يحققون فوزين أو أكثر، فلا أحد ينتظر فارق الأشواط.', '**نصف النهائي.** يبقى أربعة أزواج.', '**النهائي.** ملعب واحد والجميع يشاهد.']],
 ['p', 'يلعب كل زوج 3 مباريات على الأقل و6 على الأكثر. مدة المباراة 20 دقيقة على ساعة واحدة للجميع، مع 3 دقائق للتبديل. وإذا تعادل الفريقان عند الصافرة، تحسمها نقطة أخيرة واحدة.'],
 ['h', 'البيوت والأرض'],
 ['p', 'ينتمي كل لاعب إلى بيت واحد طوال الشهر: نزوى أو بهلاء أو جبرين أو نخل. الشريك يتغير، والبيت لا يتغير. إذا فاز لاعب من نزوى مع لاعب من بهلاء، يحصل كل منهما على 3 نقاط لبيته.'],
 ['t', [50, 50], [['يبدأ من جديد كل ليلة', 'يتراكم طوال الشهر'], ['**نتيجة البيت.** متوسط نقاط لاعبيه في تلك الليلة، فلا أفضلية للبيت الأكبر', '**الأرض.** كل قطعة تبقى لكم حتى يأخذها بيت آخر'], ['**القرعة.** شركاء جدد ومنافسون جدد', '**نقاط اللاعب.** تُحسب أفضل 5 ليالٍ له في ترتيب الثلاثة الأوائل']]],
 ['b', ['**أخذ الأرض:** أفضل بيت في الليلة يأخذ 3 قطع، والثاني يأخذ قطعة واحدة. يحتاج البيت إلى 4 لاعبين على الأقل في تلك الليلة ليأخذ أي أرض.', '**خسارة الأرض:** القطعة التي تؤخذ من بيت آخر تُخصم من رصيده وتُضاف إلى رصيدكم.', '**الخريطة:** 52 قطعة من عُمان. يبدأ كل بيت بحصنه الرئيسي، ولا يمكن لأحد أخذه.', '**الحجم:** لا حد لعدد أعضاء البيت، ويمكن للأصدقاء الانضمام معًا. ويلعب كل لاعب في الليالي التي تناسبه.']],
 ['s', 'مثال على ليلة واحدة'],
 ['t', [52, 24, 24], [['', 'نزوى', 'نخل'], ['قبل الليلة', '8', '9'], ['نزوى تفوز بالليلة وتأخذ 3 قطع: واحدة من نخل واثنتان خاليتان', '**11**', '**8**']]],
 ['i', ['ft-map', 'ft-home'], 'تصاميم أولية: الخريطة على الشاشة الكبيرة، وهاتف اللاعب. النتائج غير حقيقية.'],
 ['h', 'القادة واختيار اللاعبين'],
 ['p', 'لكل بيت قائد ونائب قائد. يختارهم النادي من اللاعبين الذين يحضرون كل ليلة تقريبًا ويحافظون على حماس بيتهم، وليس بالضرورة أفضل أربعة لاعبين.'],
 ['s', 'ماذا يفعل القائد'],
 ['b', ['يختار اللاعبين في ليلة الاختيار.', 'يشجّع بيته على التصويت، ويحسم القرار إذا تعادلت الأصوات.', 'يقرر متى تُستخدم بطاقة الحصن.', 'يحدد الزوج الذي يلعب مباراة العاصمة في الختام.']],
 ['p', 'لا يقرر القائد من يلعب كل ليلة. يمكن لأي لاعب التسجيل مع أي شريك.'],
 ['s', 'كيف يتم الاختيار'],
 ['n', ['**يسجّل اللاعبون** حتى يوم الثلاثاء 2 فبراير.', '**يقسمهم النادي إلى أربعة مستويات** حسب نقاطهم في Heist وHEADLINERS.', '**تحدد القرعة من يختار أولًا.**', '**يختار كل قائد لاعبًا واحدًا في كل جولة، مستوى بعد مستوى.** ينعكس الترتيب في كل جولة: من بدأ أولًا يختار أخيرًا في الجولة التالية. وهكذا يحصل كل بيت على المزيج نفسه من اللاعبين الأقوياء والجدد.', '**يوزَّع المستوى الأخير بالقرعة،** حتى لا يبقى أحد ينتظر إلى النهاية.']],
 ['b', ['**الأصدقاء** يمكنهم طلب البقاء معًا، ويُحسبون اختيارين.', '**من ينضم لاحقًا** يذهب إلى البيت الذي لديه أقل عدد من اللاعبين النشطين. لا يختاره القادة، فلا يستطيع أي بيت ضم نجم في منتصف الموسم.']],
 ['i', ['ft-houses', 'ft-draft'], 'تصاميم أولية: البيوت الأربعة، وليلة الاختيار على الشاشة الكبيرة. الاختيارات غير حقيقية.'],
 ['h', 'كيف تبقى المنافسة متقاربة'],
 ['p', 'الشهر طويل، ولا يجب أن يخرج أي بيت من المنافسة مبكرًا.'],
 ['b', ['**مهاجمة المتصدر:** رصيده ينقص ورصيدكم يزيد.', '**المركز الأخير يرى أكثر:** تغلق البيوت الأخرى تصويتها الساعة 5 مساءً. ويرى البيت الأخير أهدافها، ثم يصوّت قبل 5:30.', '**الختام مضاعف:** أفضل بيت يأخذ 6 قطع، والثاني يأخذ قطعتين.', '**العاصمة:** لا يمكن لأحد أخذ مسقط قبل الختام. يرسل كل من البيتين المتصدرين أفضل زوج لديه لمباراة أخيرة، والفائز يأخذها.']],
 ['h', 'الاستراتيجية'],
 ['p', 'ثلاث خطوات تجعل اللاعبين يتخذون قرارات قبل الليلة وخلالها. **الاستراتيجية تؤثر على الأرض فقط.** نقاط اللاعب نفسه تأتي من الفوز بالمباريات وحده.'],
 ['s', '1. التصويت على الهدف، من الأسبوع 1'],
 ['p', 'يصوّت كل بيت من هواتف أعضائه على الأرض التي يريد مهاجمتها. ويختار أيضًا قطعة واحدة من أرضه ليحرسها.'],
 ['b', ['أفضل بيت يأخذ هدفه وقطعتين إضافيتين مجاورتين لأرضه.', 'البيت الثاني يأخذ هدفه فقط.', 'إذا كان صاحب الأرض يحرسها، لا يحصل البيت الثاني على شيء. أفضل بيت وحده يستطيع كسر الحراسة.']],
 ['s', '2. قوى الحصون، من الأسبوع 2'],
 ['p', 'بعض الحصون تأتي مع بطاقة. إذا ملكتم الحصن فالبطاقة لكم. تُستخدم كل بطاقة مرة واحدة.'],
 ['t', [24, 18, 58], [['البطاقة', 'الحصن', 'ماذا تفعل'], ['الدرع', 'إزكي', 'أحد حصونكم لا يمكن أخذه في تلك الليلة'], ['الغارة', 'سناو', 'تأخذون قطعتين حتى لو جاء بيتكم ثانيًا'], ['السفينة', 'صور', 'تهاجمون أي مكان على الساحل، وليس المجاور فقط'], ['برج المراقبة', 'خصب', 'ترون تصويت بيت واحد قبل إغلاقه']]],
 ['i', ['ft-vote', 'ft-powers'], 'تصاميم أولية: التصويت على الهدف وقوى الحصون. الأصوات غير حقيقية.'],
 ['s', '3. الرهان السري، من الأسبوع 3'],
 ['p', 'قبل بداية اللعب، يختار كل زوج سرًّا واحدة من أول ثلاث مباريات لتُحسب مضاعفة لبيتيهما. لا تعرض الشاشة الكبيرة الاختيار إلا بعد انتهاء المباراة. الرهان على النقاط فقط ولا يدخل فيه أي مال.'],
 ['b', ['**عند الفوز:** يحصل بيت كل لاعب من الزوج على 3 نقاط إضافية.', '**عند الخسارة:** تذهب النقاط الإضافية إلى بيتي الزوج الفائز.']],
 ['i', ['ft-bet', 'ft-reveal'], 'تصاميم أولية: اختيار الرهان، والشاشة الكبيرة عند نجاحه. النتيجة غير حقيقية.'],
 ['h', 'على ماذا يتنافسون'],
 ['b', ['**البيت الفائز:** كأس يحمل اسمه، والخريطة النهائية على جدار النادي، وجائزة للأعضاء الذين لعبوا 4 ليالٍ أو أكثر.', '**أفضل ثلاثة لاعبين** في الشهر.', '**أفضل لاعب في كل بيت،** فحتى البيت الأخير لديه ما يفوز به.', '**بطلا كل ليلة.**']],
 ['h', 'أسئلة للنقاش'],
 ['b', ['**المدة:** هل 11 ليلة خلال الشهر مناسبة؟ وهل نلعب أصلًا في العشر الأواخر؟', '**الاستراتيجية:** هل خطوة جديدة واحدة كل أسبوع هي السرعة المناسبة؟', '**القادة:** من هم القادة الأربعة المناسبون؟', '**المركز الأخير:** هل رؤية أهداف الآخرين أولًا طريقة عادلة لمساعدته؟', '**وقت الانتهاء:** الليلة التي تبدأ الساعة 9:15 مساءً تنتهي قرابة 12:45 صباحًا. هل هذا مناسب؟', '**الولاء للبيت:** إذا كان اللعب ممكنًا مع أي لاعب، كيف نجعل البيت أكثر من مجرد شعار؟']]] };

function make(L) {
  const font = L.rtl ? (process.env.FONT_AR || 'Arial') : 'Arial', W = 9638, F = { ascii: font, hAnsi: font, cs: font, eastAsia: font };
  const runs = (s, o = {}) => s.split('**').map((x, i) => x && new D.TextRun({ text: x, bold: i % 2 === 1 || o.bold, color: o.color, size: o.size, italics: o.italics, font: F, rightToLeft: L.rtl })).filter(Boolean);
  const P = (s, o = {}) => new D.Paragraph({ children: runs(s, o), bidirectional: L.rtl, alignment: o.align || D.AlignmentType.START, spacing: { before: o.before || 0, after: o.after ?? 140, line: 300 }, heading: o.heading, numbering: o.numbering, keepNext: o.keepNext, keepLines: true });
  const none = { style: D.BorderStyle.NONE, size: 0, color: 'FFFFFF' }, line = { style: D.BorderStyle.SINGLE, size: 4, color: 'D8CDB4' }; let num = 0; const out = [P(L.title, { heading: D.HeadingLevel.TITLE, after: 60 }), P(L.sub, { color: '6B5A3E', after: 260 })];
  for (const b of L.body) {
    if (b[0] === 'p') out.push(P(b[1])); if (b[0] === 'h') out.push(P(b[1], { heading: D.HeadingLevel.HEADING_1, before: 320, after: 120 })); if (b[0] === 's') out.push(P(b[1], { heading: D.HeadingLevel.HEADING_2, before: 200, after: 80 }));
    if (b[0] === 'b' || b[0] === 'n') { num++; b[1].forEach(x => out.push(P(x, { after: 90, numbering: { reference: b[0] === 'b' ? 'bul' : 'num', level: 0, instance: num } }))); out.push(new D.Paragraph({ children: [], spacing: { after: 40, line: 120 } })); }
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
