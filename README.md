# DEPS Gen AI

### Description
Package with LLM Providers and their models integrations


## Requirements

* [Docker](https://www.docker.com/).
* [Poetry](https://python-poetry.org/) for Python package and environment management.


## Local development

### General workflow

By default, the dependencies are managed with [Poetry](https://python-poetry.org/), go there and install it.

You can install all the dependencies with:

```console
$ poetry install
```

Then you can start a shell session with the new environment with:

```console
$ poetry shell
```

Now you are ready to run project locally.

### Running tests

Before running tests, linters, etc. make sure that you've built docker image with dev dependencies.
For building it, run:
```console
make build-tests
```
Then you can run commands from makefile
