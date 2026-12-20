.PHONY: check

check:
	@python3 scripts/check-readme.py
	@test -f press-release/2027-01-01-beonux-v0.0.1-launch.md
	@test -f fact-sheet/beonux-v0.0.1-fact-sheet.md
	@test -f reviewers-guide/beonux-v0.0.1-reviewers-guide.md
	@test -f faq/beonux-faq.md
	@test -f briefing-deck/beonux-briefing-deck.md
	@test -f brand-guidelines/trademark-and-asset-usage.md
	@test -f outreach/distro-launch-and-release-plan.md
	@test -f assets/beonux-demo.gif
	@echo "[check] beonux-press checks passed."
