# Changelog

All notable changes to this project will be documented in this file.

## [0.0.1] - unreleased

### Highlights

* **Everything to write about Beonux**: the press release, the facts and a guide for reviewers, in English and French.
* **Ready to print**: each document is also a PDF file on A4.

### Changes

- Use the darker accent `#393D8F` and the lighter quiet text `#B6B6CF` of the desktop. Every pair of text and background now reaches 7:1.
- Name the light background of Beonux as it is, `#F2ECE3`, on the brand page and in the brand guidelines.
- Run the tests on a Mac in CI too.
- Measure the complexity of the JavaScript in `make check`, with the limits of the Python code, and split the long functions.
- Read every command on every page of the documentation in `make check`, not only on four pages, and hold the licence of every file in CI.
- Show one row of ten windows through both computers of the opening. It glides to its end and back without a stop, each new window opens with a small pop, and the computers are larger.
- Stand every page on a plain ground. The picture behind them had no maker whom we know.
- Put the wallpaper Peak on the covers of the documents, with words that reach 7 to 1.
- Search as in Beonux: Ctrl + K, Command + K or the field at the top open the launcher, the best place is chosen, and Enter opens it. Answers still come from these pages, in your browser.
- Use the colours and the controls of Beonux, as on beonux.com: every text reaches a contrast of 7 to 1.
- Let more connections wait for the server of the browser tests, so that a busy computer no longer makes a page look broken.
- Name the handbook by its address, docs.beonux.com.
- List everything that comes from other people, with a reason for each, and hold the number of packages in `make check`.
- Check every link in the Markdown files and between the finished pages in `make check`.
- Show how to check who signed the work, with the public keys in `KEYS.asc`.
- Load the film of the opening once its window comes into view, not before.
- Rebuild the briefing deck, in English and French: five slides, one sentence and one large picture each. The old slides told the presenter what to do and showed the audience a wallpaper.
- Hold the format of the Python code in CI, next to its style. Two programs that were longer than 500 lines are split, and a function whose description only repeats its name no longer passes.
- Say that Beonux is free and its software is open source, and that the icons, the logo and the name are protected.
- Initial `v0.0.1` release.
- Show pictures of a finished Beonux in place of drawings. One list names each picture and the run that took it, and the gallery, the press kit, the slides and the share picture follow it. The build stops at a picture that no run took.
- Say that the press kit holds eight documents, with the slides in French.
- Cut the stylesheet of 1,800 lines into parts of at most 282, joined by the build. The pages get the same file as before.
- Split the last long functions, so no program needs an exception for complexity any more. Tests hold the length of programs and functions, and the golden ratio of spaces, text sizes and widths.
- Take out the Lean proofs that were copied from another repository and proved nothing about this one.
- Say that only Audio Player isn’t out yet, now that Video Player plays films in a test image.
- Stop saying that Beonux goes online only after the first sign-in.
- Call System Settings by one French name, the one that the system shows.
- Keep the moving picture of the opening whole in every window, from a large display to a small phone. A check measures it.
- Keep every word whole and every button in reach on a 320-pixel phone, and check it on each page.
- Give the opening the header, sizes and places of beonux.com, so that nothing jumps between the sites. A check measures it.
- Take the launch schedule and its plan out of the site and the press kit.
- Link to files on the main branch, so that links keep working after the release.
- Link to the credits of the photographers in the footer.
- Follow standards v0.0.28. Diagrams say what they show, in light and dark, and a check keeps them so.
- Measure every Python script, also the ones that a test starts, and cover each of their lines with a test. The old check counted three scripts. The tests found faults, now mended: the layout check gives a slow browser time to start and reads the text after a picture in a menu, and the search index keeps a comment in a code block out of the headings. A backslash in a press document prints as one, and a line that cannot be set is an error; it ran for ever.
- Lighten Periwinkle, the accent on dark surfaces, from `#9CA2FF` to `#ACB2FF`.
- Drop the launch date everywhere: the release waits for the signed image, and the embargo ends with the release. Build the launch plan in Beonux Sans, and stop printing two stars in the reviewers guide.
- Correct the pages and the seven documents: Beonux has its own window manager and opens Files, not Yazi. Say what 0.0.1 does not do.
- Give every heading a name, so that the lists on a page, the search and the links between pages open the right section. 72 links led nowhere, and the build now stops at one.
- Rewrite the search descriptions, and name the author in the footer.
- Darken links on light pages from `#4349C8` to `#363BA2`, for a contrast of at least 7 to 1.
- Keep French signs such as : and ? on the line of their word. The generator had made their no-break spaces plain.
- Check the Python code with ruff in CI. Functions that are still too complex are listed in `ruff.toml`, and that list may only get shorter.
- Open faster on a phone: load small font files, ask for the opening picture early, and keep the page still while it loads. The fonts are the current ones, with the x in one piece, also in the documents and the press kit.
- Print every page on A4, in the golden ratio, without menus or buttons, and without a grey ground.
- Set the seven documents anew: a title band instead of a cover sheet, and a picture on each slide. They take 13 pages instead of 20.
- Call the press release and the reviewer's guide drafts. They are public, so nothing is under embargo.
- Write the press release for its readers, in English and French, with the quote its maker chose. Each is one A4 sheet, and text copied from the PDF keeps its hyphens.
- Check with `make live-pictures` that every picture and film of the site is online.
- Name every test after what is true when it passes, and check the names of tests and functions in `make check`.
- Get ready to publish media.beonux.com on Cloudflare, with a preview for each pull request. An address that does not exist shows a page in its own language.
- Take out files that the generator adds and that are empty or describe a service that does not exist, and name the security contact.
- Send the three remaining security headers that the website standard asks for.
