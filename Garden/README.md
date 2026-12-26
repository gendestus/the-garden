# The Garden  /  research kit 1.0

Start with dispatches/00-The-Garden.md for the public premise. Build G001 from Protocol.md. The first milestone is a four-choice task you can inspect in a debugger. No simulator, trained agents or observations ship with this kit.

1. Implement the environment, then run the isolation tests in Protocol.md. Save a failing trace during development and a passing trace after repair, if applicable. Write Field Note 01 from those tests.
2. Run the pilot. Record actual wall time, peak memory and any revisions in Journal.md. Benchmark on Debian with Ollama unloaded. Use Windows for analysis and replays. Either machine can run the reporting tool with stock Python 3.10+.
3. Commit the protocol, final configuration, test report and seed list before confirmation. Record the commit and date in Journal.md. A local commit documents your plan. Publish the dated plan before collecting outcomes if you want a public preregistration.
4. Export one CSV per completed study using results.csv as the header. Run python report.py results.csv > field-note-03.md from this directory. Check the exit code. The tool requires all 24 seed pairs and emits a Markdown results draft and table. It checks counts and IDs. Only your implementation can verify isolation, replay pairing and training integrity.
5. Follow dispatches/Editorial.md. Keep pilots separate. Add a verified scene or failure to the generated draft before publication. Share Journal.md, the aggregate CSV and a short trace with a future writing session for continuity. No background connection or automatic publishing is assumed.

For the next phase see Island.md. Keep the long-term question visible even when the first few weeks are mostly debugging.
