import { play, rounds, shuffle, num } from './case.js'
import { garage } from './scene.js'
import D from './data.json'
const F = D.facts, SEV = ['', 'Trivial Damage', 'Minor Damage', 'Total Loss', 'Major Damage'], pct = x => Math.round(100 * x) + '%'
const look = (c, i) => ({ sev: SEV.indexOf(c.sev), side: c.hit === 'Rear Collision' ? 1 : c.hit === 'Side Collision' ? 2 : 0, color: i, gone: c.type === 'Vehicle Theft' })
const dials = (c, end) => [['Car', c.car, ` ${c.year}`], ['What happened', c.type.replace('Vehicle Theft', 'Stolen').replace('Collision', 'crash')], ['Damage', c.sev.replace(' Damage', ''), '', null, end && c.sev === 'Major Damage'], ['Claim', '$' + num(c.sum), '', c.sum / 1e5], ['Time', `${c.hour}:00`], ['Witnesses', c.wit]]
play({
  repo: 'insurance-fraud-detection', world: garage, look: { exposure: 1.05, bloom: .35, threshold: 1.15 }, bakeAt: [0, 1.6, 2], first: { sev: 4, side: 0, color: 0 }, replay: 'Check ten claims',
  views: { intro: t => t ? [[-4.6, 1.9, 5.4], [-.3, -.1, 0], 56] : [[-4.9, 1.65, 4.3], [-1.35, 1.0, .2], 47], play: t => t ? [[-4.4, 2.0, 5.2], [-.2, -.9, 0], 58] : [[-4.5, 1.75, 4.2], [-.1, .45, 0], 48], story: t => t ? [[-4, 1.8, 5.6], [0, -1.2, 0], 58] : [[-3.4, 1.6, 5.0], [1.3, .9, 0], 47] },
  game(api, turn) {
    const f = shuffle(D.claims.filter(c => c.fraud), turn + 1).slice(0, 5), o = shuffle(D.claims.filter(c => !c.fraud), turn + 4).slice(0, 5), L = shuffle([...f, ...o], turn + 9)
    rounds(api, L.map((c, i) => ({ msg: i ? 'Pay it, or send someone to look?' : 'A real claim from the file. Half of these ten were later marked as fraud. Pay it, or send someone to look?', dials: dials(c), scene: look(c, i), judge: k => { const ok = !!k === !!c.fraud, m = c.sev === 'Major Damage'; return { ok, dials: dials(c, true), head: c.fraud ? k ? 'Good catch' : 'That was fraud' : k ? 'Honest claim' : 'Right to pay', msg: c.fraud ? m ? 'Major damage. Six in ten of these claims were fraud.' : `Hard to see. Only ${c.sev === 'Total Loss' ? '13' : c.sev === 'Minor Damage' ? '11' : '7'} in 100 claims with this damage were fraud.` : m ? 'Major damage is the best sign in the file, but four in ten are still honest.' : 'Nothing here pointed to fraud.' } } })), {
      name: 'Claim', choices: [['Pay it', 'go'], ['Investigate', 'stop']], next: 'Next claim', end(ok) {
        const r = L.filter(c => (c.sev === 'Major Damage') === !!c.fraud).length, m = L.filter(c => c.model === c.fraud).length, y = ok.filter(Boolean).length
        api.set({ sev: 4, side: 0, color: 0 }); api.say(`${y} of 10 right`, 'The size of the claim, the hour and the witnesses say almost nothing. One field does most of the work: how badly the car was damaged.'); api.dials([['You', y, ' of 10', y / 10], ['Rule: check major damage', r, ' of 10', r / 10], ['Machine learning', m, ' of 10', m / 10]]); api.acts([['See the answer from 1,000 claims', api.story, 'go'], ['Ten more', api.again]])
      }
    })
  },
  steps: [
    [pct(F.fraud / F.claims), 'of claims were marked as fraud', `That is ${F.fraud} of 1,000. An investigator cannot visit them all. Say there is time for ${F.checks} visits. Which claims get one?`, { sev: 1, side: 0, color: 3 }],
    [F.by_size, 'found by checking the biggest claims', `This feels right, and it hardly helps. Picking ${F.checks} claims with closed eyes would find about ${F.luck}.`, { sev: 3, side: 1, color: 2 }],
    [F.major, 'found by one simple rule', `Visit every claim with <b>major damage</b>. The same ${F.checks} visits now find two thirds of all fraud. No computer needed.`, { sev: 4, side: 0, color: 0 }],
    [F.model, 'found by machine learning', `A random forest that reads 33 fields finds only ${F.model - F.major} more. So I asked what it had learned.`, { sev: 4, side: 2, color: 1 }],
    ['Chess', 'is what the model had learned', `${F.chess_fraud} of ${F.chess} claimants who play chess are marked as fraud. That is a quirk of this file, not of chess players. Without the hobby column the model finds ${F.model_no_hobby}, fewer than the simple rule. I would use the rule.`, { sev: 2, side: 2, color: 4 }]]
})
