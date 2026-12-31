// What a visitor does on the site, and what must happen. scripts/browser_coverage.py runs each visit.
window.visits = (() => {
  const one = (selector, inside = document) => inside.querySelector(selector);
  const wait = time => new Promise(resolve => setTimeout(resolve, time));
  function must(truth, message) { if (!truth) throw new Error(message); }
  async function until(check, message) {
    for (let turn = 0; turn < 100; turn += 1) { if (check()) return; await wait(50); }
    throw new Error(message);
  }
  function key(target, name, more = {}) {
    const press = new KeyboardEvent('keydown', {key: name, bubbles: true, cancelable: true, ...more});
    target.dispatchEvent(press);
    return press;
  }
  const field = () => one('[data-find] input');
  const panel = () => one('#find-panel');
  const results = () => [...document.querySelectorAll('.find-opt')];
  const status = () => one('.find-status').textContent;
  const launcher = () => one('dialog[data-find]');
  async function ready() {
    one('[data-find-open]').click();
    await until(() => window.DocsFind, 'the search does not load');
  }
  function type(words) { field().value = words; field().dispatchEvent(new Event('input')); }
  async function look(words) {
    panel().textContent = '';
    type(words);
    await wait(100);
    await until(() => one('.find-status') || panel().hidden, `nothing answers "${words}"`);
  }

  async function guide() {
    const button = one('[data-copy-md]');
    const label = button.textContent;
    button.click();
    await until(() => (window.copied || '').startsWith('# '), 'the page is not copied');
    must(button.textContent !== label, 'the button does not say that it copied');
    await until(() => button.textContent === label, 'the button does not get its name back');
    must(one('[data-kbd]').textContent.includes('K') && !one('[data-kbd]').textContent.includes('Ctrl'), 'a Mac sees the wrong key');
    const links = document.querySelectorAll('.toc-list a');
    for (const link of [links[1], links[0]]) {
      document.getElementById(link.getAttribute('href').slice(1)).scrollIntoView({behavior: 'instant'});
      await until(() => link.getAttribute('aria-current') === 'location', 'the contents do not follow the page');
    }
  }

  async function folds() {
    await until(() => matchMedia('(min-width: 81rem)').matches && one('.doc-toc').open, 'the contents stay closed on a large screen');
    must([...document.querySelectorAll('details.fold')].every(fold => fold.open), 'a list stays closed on a large screen');
    must(one('[data-kbd]').textContent.startsWith('Ctrl'), 'a PC sees the wrong key');
  }

  async function shortcuts() {
    must(!one('.doc-toc').open, 'the contents cover a phone');
    const menu = one('#nav-toggle');
    menu.click();
    must(one('#site-nav').classList.contains('is-open') && menu.getAttribute('aria-expanded') === 'true', 'the menu does not open');
    menu.click();
    must(menu.getAttribute('aria-expanded') === 'false', 'the menu does not close');
    const toggle = one('#find-toggle');
    toggle.click();
    must(launcher().open && document.activeElement === field(), 'the search does not take the keyboard');
    launcher().close();
    must(!key(document.body, 'a').defaultPrevented, 'a letter is taken from the page');
    must(key(document.body, '/').defaultPrevented && document.activeElement === field(), 'the slash does not open the search');
    must(!key(field(), '/').defaultPrevented, 'a slash cannot be typed');
    launcher().close();
    must(key(document, 'k', {ctrlKey: true}).defaultPrevented && document.activeElement === field(), 'the shortcut does not open the search');
    launcher().close();
    key(document.body, 'K', {metaKey: true});
    must(document.activeElement === field(), 'the Mac shortcut does not open the search');
    one('[data-ask]').click();
    await until(() => window.DocsFind, 'the question button does not load the search');
    one('[data-ask]').click();
    must(document.activeElement === field(), 'the question button does not open the search');
  }

  async function header() {
    const head = one('.masthead');
    const link = one('.prose a, .prose button');
    const under = () => { scrollBy({top: link.getBoundingClientRect().top - 5, behavior: 'instant'}); link.blur(); link.focus({preventScroll: true}); };
    must(getComputedStyle(head).position === 'sticky', 'the header does not stay');
    under();
    must(link.getBoundingClientRect().top >= head.getBoundingClientRect().bottom, 'the header hides what has the keyboard');
    link.blur();
    scrollTo({top: 0, behavior: 'instant'});
    link.focus({preventScroll: true});
    must(scrollY === 0, 'the page jumps for no reason');
    one('.brand').focus();
    one('.masthead-in').style.minHeight = '400px';
    await until(() => head.offsetHeight >= 400, 'the header does not grow');
    dispatchEvent(new Event('resize'));
    must(getComputedStyle(head).position === 'relative', 'a tall header covers the page');
    under();
    document.dispatchEvent(new Event('focusin'));
    must(link.getBoundingClientRect().top < 10, 'the page moves for a header that left');
  }

  async function copyFails() {
    const button = one('[data-copy-md]');
    button.setAttribute('data-copy-md', '#the-text');
    button.click();
    await until(() => location.hash === '#the-text', 'a failed copy does not lead to the text');
  }

  async function theme() {
    const button = one('#mode-toggle');
    const chosen = () => document.documentElement.getAttribute('data-theme');
    const name = () => one('#mode-state').textContent;
    const system = name();
    must(chosen() === null, 'the page does not follow the system');
    button.click();
    must(chosen() === 'light' && localStorage.getItem('docs-theme') === 'light', 'light is not kept');
    button.click();
    must(chosen() === 'dark' && name() === button.dataset.labelDark, 'dark is not named');
    button.click();
    must(chosen() === null && name() === system && localStorage.getItem('docs-theme') === null, 'the system theme does not come back');
  }

  async function savedTheme() {
    must(document.documentElement.getAttribute('data-theme') === 'dark', 'the saved theme is lost');
    must(one('#mode-state').textContent === one('#mode-toggle').dataset.labelDark, 'the saved theme is not named');
    must(!document.documentElement.classList.contains('no-js'), 'the page thinks scripts are off');
  }

  async function noStorage() {
    const button = one('#mode-toggle');
    button.click();
    must(document.documentElement.getAttribute('data-theme') === 'light', 'a theme needs storage');
    button.click();
    button.click();
    must(!document.documentElement.hasAttribute('data-theme'), 'the system theme needs storage');
  }

  async function language() {
    const box = one('details.ap-lang');
    const button = one('summary', box);
    must(one('.ap-lang-item[data-lang="fr"]', box).getAttribute('href') === `/fr${location.pathname}`, 'French does not lead to this page');
    box.open = true;
    await wait(50);
    must(one('.ap-lang-menu', box).getBoundingClientRect().right <= innerWidth, 'the languages leave the screen');
    dispatchEvent(new Event('resize'));
    key(document, 'a');
    must(box.open, 'a letter closes the languages');
    button.focus();
    key(document, 'Escape');
    must(!box.open && document.activeElement === button, 'Escape does not close the languages and return');
    key(document, 'Escape');
    box.open = true;
    one('main').click();
    must(!box.open, 'a click outside does not close the languages');
  }

  async function search() {
    await ready();
    type('windows');
    await until(() => one('.find-status'), 'the wait is not explained');
    must(status() === one('[data-find]').dataset.loading, 'the wait is not explained');
    await until(() => results().length > 1, 'the search finds nothing');
    must(results().every(link => new URL(link.href).origin === location.origin), 'a result leaves the site');
    must(results()[0].getAttribute('aria-selected') === 'true', 'the best place is not chosen at once');
    key(field(), 'ArrowDown');
    must(results()[1].getAttribute('aria-selected') === 'true', 'the down arrow does not reach the second result');
    key(field(), 'ArrowUp');
    key(field(), 'ArrowUp');
    must(field().getAttribute('aria-activedescendant') === results().at(-1).id, 'the up arrow does not go round');
    results().at(-1).href = '#chosen';
    key(field(), 'Enter');
    must(location.hash === '#chosen', 'Enter does not open the chosen result');
    one('.launcher-panel').click();
    must(launcher().open, 'a press inside closes the launcher');
    must(!key(field(), 'Escape').defaultPrevented, 'the browser cannot close the launcher with Escape');
    launcher().click();
    must(!launcher().open, 'a press beside the launcher does not close it');
  }

  async function searchFails() {
    await ready();
    await look('');
    type('windows');
    await until(() => one('.find-status'), 'a failed search shows nothing');
    must(!results().length, 'there are results without an index');
  }

  async function front() {
    const button = one('[data-ask]');
    const question = button.dataset.ask;
    button.click();
    await until(() => one('.find-answer', panel()), 'the question on the front page gets no answer');
    must(field().value === question, 'the question is not shown');
    must(one('.find-cite', panel()), 'the answer does not name its source');
  }

  async function commands() {
    one('.code-wrap .copy-btn').click();
    await until(() => window.copied === one('.code-wrap pre').textContent.trim(), 'the commands are not copied');
  }

  async function tabs() {
    const [first, second] = document.querySelectorAll('[role=tab]');
    const [one1, two] = document.querySelectorAll('.tab-panel');
    const list = one('[role=tablist]');
    must(first.textContent === 'Mac' && second.textContent === '2' && !one1.hidden && two.hidden, 'the first tab is not shown');
    second.click();
    list.click();
    must(!two.hidden && one1.hidden, 'the second tab does not open');
    second.blur();
    must(!key(list, 'ArrowRight').defaultPrevented, 'the tabs take a key from the page');
    second.focus();
    must(!key(second, 'a').defaultPrevented, 'the tabs take a letter');
    key(second, 'ArrowRight');
    must(document.activeElement === first && !one1.hidden, 'the tabs do not go round');
    key(first, 'ArrowLeft');
    must(document.activeElement === second && !two.hidden, 'the tabs do not go back');
    const copy = one('.tab-bar .copy-btn');
    copy.click();
    await until(() => window.copied === 'second command', 'the open tab is not copied');
    two.hidden = true;
    copy.click();
    await until(() => window.copied === '', 'a closed tab is copied');
    one('.code-wrap:last-child .copy-btn').click();
    await until(() => window.copied === 'a command', 'the command is not copied');
    must([...document.querySelectorAll('.code-bar span')].map(name => name.textContent).join() === ',sh', 'the language is not named');
  }

  async function noCopies() {
    const button = one('.copy-btn');
    button.click();
    await wait(50);
    must(button.textContent === 'Copy', 'the button claims a copy that was not made');
  }

  async function answers() {
    await ready();
    await look('window');
    must(results().length === 3 && !one('.find-answer'), 'one page fills the results');
    launcher().close();
    one('[data-find-open]').click();
    must(!panel().hidden && results().length === 3 && getSelection().toString() === 'window', 'the last search does not come back');
    await look('how to open a window window?');
    must(document.querySelectorAll('.find-cite').length > 1 && one('.find-sources').children.length, 'the answer has no sources');
    must(one('.find-answer mark'), 'the words of the question are not marked');
    await look('printer?');
    must(one('.find-answer-t').textContent === 'Not in these pages', 'a heading alone is taken for an answer');
    await look('scanner?');
    must(one('.find-answer-t').textContent === 'Not in these pages', 'a title alone is taken for an answer');
    await look('batery');
    must(one('.find-title').textContent === 'Battery', 'a misspelled word finds nothing');
    must(one('.find-snip').textContent.endsWith('\u2026'), 'a long text is not shortened');
    await look('display');
    must(results().length === 1, 'a word with the same meaning finds nothing');
    await look('batteries win');
    must(results().length > 1, 'the start of a word finds nothing');
    for (const nothing of ['zqx', 'zqxzqx', 'the', 'a 7']) {
      await look(nothing);
      must(status() === 'Nothing found' && !results().length, `"${nothing}" finds something`);
    }
    key(field(), 'ArrowDown');
    key(field(), 'Enter');
    must(one('.find-answer-t').textContent === 'Not in these pages', 'Enter does not ask');
    key(field(), 'a');
    await look('');
    key(field(), 'Enter');
    must(panel().hidden, 'an empty search shows results');
    window.DocsFind.ask('');
    must(panel().hidden, 'an empty question opens the results');
  }

  async function bare() {
    const [first, second, third] = document.querySelectorAll('details.ap-lang');
    first.open = true;
    second.open = true;
    third.open = true;
    await wait(50);
    must(one('.ap-lang-menu', first).getBoundingClientRect().left >= 7, 'the languages leave the screen on the left');
    must(one('.ap-lang-menu', third).getBoundingClientRect().right <= innerWidth - 7, 'the languages leave the screen on the right');
    document.activeElement.blur();
    key(document, 'Escape');
    must(!first.open && !second.open && !third.open, 'Escape leaves a list open');
    one('#mode-toggle').click();
    must(one('#mode-state').textContent === 'Light', 'the theme has no name');
    one('#mode-toggle').focus();
    must(!one('.masthead'), 'this page has no header');
  }

  async function empty() {
    must(!one('.ap-lang') && !window.DocsFind, 'this page is not empty');
  }

  // Move the row of the opening on to a moment, in thousandths of a second.
  const goTo = (stage, moment) => stage.getAnimations({subtree: true}).forEach(motion => {
    if (motion.effect.getTiming().iterations === Infinity) motion.currentTime = moment;
  });

  async function opening() {
    const stage = one('[data-stage]');
    const button = one('.motion-toggle', stage);
    stage.scrollIntoView({behavior: 'instant', block: 'center'});
    await until(() => stage.classList.contains('moving') && !stage.classList.contains('paused'), 'the opening does not move');
    const box = name => one(name, stage).getBoundingClientRect();
    // How much of a window one screen shows, in points of the desktop.
    const seen = (screen, name) => {
      const pane = box(`.${screen} .pane`), win = box(`.${screen} .${name}`);
      return Math.max(0, Math.min(win.right, pane.right) - Math.max(win.left, pane.left)) / pane.width * (screen === 'laptop' ? 1728 : 1920);
    };
    // Both screens show the 13 points between them, so a window on both is seen that much more than its width.
    const crosses = (name, width) => Math.abs(seen('laptop', name) + seen('display', name) - width - 13) < 2;
    const shown = name => getComputedStyle(one(name, stage)).opacity === '1';
    button.click();
    must(stage.classList.contains('paused'), 'the pause button does not pause');
    goTo(stage, 0);
    must(seen('laptop', 'film') > 400 && seen('display', 'film') > 400 && crosses('film', 844), 'the display does not go on where the laptop cuts the film');
    must(seen('display', 'calendar') > 1035 && !shown('.display .plan') && !shown('.display .settings'), 'a window is open before its turn');
    goTo(stage, 5300);
    must(seen('laptop', 'balloon') > 100 && crosses('balloon', 844), 'the two parts of a window drift apart as the row moves');
    must(seen('display', 'settings') > 842 && shown('.display .settings'), 'the last window does not stand open at the end of the row');
    must(!shown('.laptop .songs') || seen('laptop', 'songs') === 0, 'the first windows are still there at the end of the row');
    goTo(stage, 8800);
    must(seen('laptop', 'songs') > 842 && shown('.laptop .songs'), 'the row does not come back to the audio player');
    button.click();
    must(!stage.classList.contains('paused'), 'the pause button does not start again');
    scrollTo({top: document.body.scrollHeight, behavior: 'instant'});
    await until(() => stage.classList.contains('paused'), 'the opening moves on out of sight');
  }

  async function lostPicture() {
    one('[data-stage]').scrollIntoView({behavior: 'instant', block: 'center'});
    await until(() => one('[data-stage]').classList.contains('moving'), 'a lost picture holds the whole row');
    must(window.refused, 'no picture was asked for');
  }

  async function still() {
    must(!one('[data-stage]').classList.contains('moving'), 'the opening moves for someone who asked for less motion');
    must(one('.motion-toggle').hidden, 'there is a pause button with nothing to pause');
  }

  return {opening, lostPicture, still, guide, folds, shortcuts, header, copyFails, theme, savedTheme, noStorage, language, search, searchFails, front, commands,
    tabs, noCopies, answers, bare, empty};
})();
