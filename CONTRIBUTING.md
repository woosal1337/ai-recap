# Contributing

Thank you for your help. This guide covers bug reports, ideas, and code changes.

## Report a bug

1. Search the open issues first.
2. Open a new issue with the "Bug report" form.
3. Give the version, the environment, and the steps to see the problem.
4. Remove names, addresses, tokens, and email addresses from logs and screenshots.

Report a security problem privately. Read [SECURITY.md](SECURITY.md).

## Suggest a feature

Open an issue with the "Feature request" form. Describe the problem first, then the change that you want.

## Change the code

1. Read [the quality gates](docs/quality.md) and [the code standards](docs/standards.md), and set up the tools.
2. Open an issue first for a large change, so that we agree on the design before you write it.
3. Work on a branch of your fork. Make the smallest change that solves the problem.
4. Add or update the tests for the behavior that you change.
5. Run the gates:

   ```bash
   python3 tools/quality.py check
   ```

6. Open a pull request. Fill in the template.

## Code rules

- Every part of the code has a purpose in the change. Leave no unused code behind.
- Reuse what the codebase has before you add something new.
- Keep prose in docs. Do not add comments inside source or configuration files. [Quality gates](docs/quality.md) list the exceptions.
- Do not add a dependency without a concrete need.
- Do not reformat code that your change does not touch.

## Commits

- Write the subject in the imperative mood, with a capital first letter, in at most 72 characters, and without a period, for example "Add the mileage chart".
- Keep each commit focused on one change.
- You are the author of what you submit. Do not name an AI tool as an author or a co-author, and do not add "Generated with" lines. The checks reject them.

## How a pull request is merged

The history of this project is linear, and the maintainer signs every commit.
The maintainer rebases your commits onto `main`. You stay the author of each commit, and the maintainer becomes its committer.
You do not need to sign your commits.

## Documentation

Write docs in short, plain sentences: active voice, one instruction for each sentence, and the same word for the same thing. Read [the writing guide](docs/writing.md).

## License

You agree that your contribution is licensed under [the license of this project](LICENSE).

## Conduct

Read the [code of conduct](CODE_OF_CONDUCT.md).
