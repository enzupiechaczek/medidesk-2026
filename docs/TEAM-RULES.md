# MediDesk team rules (summary)

The full document is the Word file from your Scrum Master. These are the rules in short.

1. **Update before you push.** Merge origin/main and your sprint branch (team-a/sprint-1 or team-b/sprint-1) into your feature branch before every push and pull request.
2. **Test everything.** All checks for your task must pass. Attach a screenshot and say how you tested.
3. **Only push to your own feature branch**, named feature/<your-name>-<task-id>-<short-name>. Never push to main, develop, team-a/*, team-b/*.
4. **Always open a pull request** into your team's sprint branch (never main). Only the Scrum Master (@enzupiechaczek) reviews and merges. Teammate approvals do not count.
5. **Safety.** Synthetic data only. No passwords, keys, .env, model.joblib or .zip files. Do not touch the other team's folders.

Flow: feature branch -> pull request -> sprint branch -> team develop -> develop -> main.

Commit messages: feat:, fix:, docs:, test: followed by a short description and AB#<task-id>.
