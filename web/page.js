export default {
  slug: 'insurance-fraud-detection', title: 'Which dent lies?', h1: 'Which dent <em>lies?</em>', layout: '', start: 'Check ten claims', alt: 'A dented car on a lift in a small garage at night.',
  desc: '1,000 car insurance claims. One simple rule finds 167 frauds. Machine learning finds 175, thanks to a strange clue.',
  intro: 'Ten real claims roll into your garage. Pay, or investigate? Then see how one simple rule compares with machine learning, and the odd thing the model had learned.',
  src: '1,000 claims from a public practice dataset. 247 are marked as fraud.',
  theme: '--back:#0a0c10;--fog:7 9 13;--text:#f4f1ea;--soft:#b5b9c2;--panel:#12161df5;--btn:#2a3341;--go:#ffc01e;--goink:#1d1500;--hot:#e5412c;--mark:#ffc01e;--rail:#2b3240;--read:#ffd668;--bad:#ff7a5c;--dlg:#171c25;--hw:700;--ls:-.005em;--rad:4px;--h1:8vw;--h1m:16vw',
  css: '#intro h1{line-height:.9}#num{font-size:clamp(70px,9vw,136px)}',
  how: '<p>Every claim in the game is a row of the file, with its true label. Half of the ten are fraud. In the file it is one in four.</p><h3>A fair comparison</h3><p>Each way of choosing gets the same 276 visits, because 276 claims have major damage. We count how many frauds those visits find.</p><h3>The model</h3><p>A random forest with 200 trees. Every claim is scored by a model that has not seen it.</p><h3>What to be careful about</h3><p>This is a small practice dataset from Kaggle and its source is not documented. The link between hobby and fraud, and even the strength of the damage rule, may not hold for a real insurer. What carries over is the habit: compare a model with one simple rule, and ask what it has learned.</p>'
}
