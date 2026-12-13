# AI Creative Studio Toolkit

An early-stage, local-first toolkit for AI creative production by AliceInWonder. It helps creators document approved character attributes, organize reference priorities, compile structured prompts, compare text identity specifications, and log production decisions.

## Quick start

Requires Python 3.10+; no third-party packages or API keys.

```sh
python toolkit.py validate examples/character.json
python toolkit.py compile examples/character.json
python toolkit.py compare examples/character.json examples/character.json
python toolkit.py log production.jsonl --shot S01 --model demo --status planned
python -m unittest discover -s tests -v
```

Copy the example JSON and edit it for your own fictional or authorized subject. `identity` contains approved permanent attributes; `scene` describes temporary attributes. References have IDs, scopes, and positive integer priorities (1 is highest). Equal priorities preserve input order. The validator catches exact field-name overlaps (case-insensitive), not semantic contradictions. `compare` returns code 1 when identity fields differ, 0 for no differences, and 2 for invalid input or I/O errors.

The production log is append-only in normal operation, not tamper-proof. Reference IDs are descriptive labels; this tool does not upload, read, or analyze images. The compiled prompt is model-agnostic and does not guarantee visual consistency. No model inference, face recognition, or automatic image comparison is included. Logs and project files may contain private information: keep personal files outside a public repository.

## Status and roadmap

Initial prototype, not a production release. Planned: a graphical editor, product-specific templates, model adapters, visual review checklists, and export formats. External adoption and cross-platform compatibility have not yet been established.

## Contributing

Open an issue describing the problem, steps to reproduce, and expected behavior. For a pull request, include a test where practical. Do not submit private client references, credentials, or content you lack rights to share.

## License

MIT; see LICENSE.
