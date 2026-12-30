# Contributing

Describe the seller workflow you want to improve and the behavior you expect. Include reproduction steps with synthetic inventory. Leave out real listings, account details and customer data.

Use Python 3.12 and install requirements.txt in a virtual environment. Run `python -m unittest -v` before opening a pull request. Add a regression test for changes to listing states. Mock external requests, including ambiguous responses and retries. Never test against a live seller account in CI.

Include the test result and any manual dashboard checks in your pull request.
