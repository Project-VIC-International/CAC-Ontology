# CAC validation with Docker Compose

The default service runs the same [release checks](validate_release.py) as the local workflow, exits with the validator’s status and exposes no port. It needs a supported Docker Engine with the Compose plugin and Linux containers. No database is required.

## Choose a validator image

Use a current, patched stable build of **Python 3.13 or 3.14** from [Docker Official Images for Python](https://hub.docker.com/_/python). Check [Python branch support](https://devguide.python.org/versions/), the base distribution, bundled pip, image provenance and current security advisories before approving a digest. Review the image for the target platform and reject unsupported components or known vulnerabilities. Record the approval and scan date alongside your deployment configuration. Repeat this review when updating the digest or when new advisories appear.

Set `CAC_PYTHON_SHA256` in the shell to the 64 lowercase hexadecimal digits of the approved [image digest](https://docs.docker.com/dhi/explore/security-concepts/digests/). Supply only the digits, without the registry, tag or `sha256:` prefix. Compose requires this value even when resolving an optional service. No runnable image is selected by default. Pinning preserves identity. It cannot establish current vulnerability status.

## Run the checks

From the repository root, create the mount point for the temporary upstream cache if it is absent. Use `mkdir -p testing/.cache` on Linux or macOS, or `New-Item -ItemType Directory -Force testing/.cache` in PowerShell.

```bash
docker compose -f testing/docker-compose.yaml config --images
docker compose -f testing/docker-compose.yaml run --rm pyshacl
```

The validator runs as an unprivileged user with a read-only checkout. It checks the interpreter version, installs wheels with [pip hash checking](https://pip.pypa.io/en/stable/topics/secure-installs/) from [requirements.txt](requirements.txt), then runs [validate_release.py](validate_release.py). It needs outbound access for the wheels and digest-checked upstream ontology files. Temporary installs and cache data disappear when the container exits. An installation error or a failed check causes a nonzero exit.

For local validation without Docker, activate a fresh Python 3.13 or 3.14 virtual environment and run the following commands.

```bash
python testing/audit_dependencies.py
python -m pip install --require-hashes --only-binary=:all: -r testing/requirements.txt
python testing/test-deployment.py
```

The local launcher checks the runtime and forwards the release validator’s exit status. See [validation](../docs/validation.md) for test coverage.

## Optional development tools

Each [Compose profile](https://docs.docker.com/compose/how-tos/profiles/) requires a separate reviewed, supported image digest. The same provenance, platform and vulnerability checks apply. A missing digest prevents that service from starting. Check the applicable licensing and startup requirements before choosing a vendor image.

| Profile | Required environment values in addition to the Python digest | Behavior |
| --- | --- | --- |
| `fuseki` | `CAC_FUSEKI_REPOSITORY` with a registry and image path, no tag or digest, and `CAC_FUSEKI_SHA256` | Requires an [Apache Jena Fuseki Main compatible image](https://jena.apache.org/documentation/fuseki2/fuseki-docker.html). Starts an empty, writable in-memory dataset at `http://127.0.0.1:3030/cac`. |
| `graphdb` | `CAC_GRAPHDB_SHA256` for [Ontotext GraphDB](https://github.com/Ontotext-AD/graphdb-docker) and a valid license file | Uses the approved image’s startup defaults and publishes the [Workbench](https://graphdb.ontotext.com/documentation/master/graphdb-standalone-server.html) on `http://127.0.0.1:7200/`. |
| `robot` | `CAC_ROBOT_SHA256` for [OBO ROBOT](https://robot.obolibrary.org/) | Runs `robot --version` with the ontology directory mounted read-only and no network. |

To check a selected configuration without pulling images, use `python testing/test-deployment.py --check-compose fuseki` with a supported local Python. Replace `fuseki` with the desired service. The command checks the active service set and digest syntax. Confirm the printed image references against the approved values before starting any service.

Run just the desired tool. Explicitly targeting a service activates its profile. For GraphDB, replace `/absolute/path/graphdb.license` with the path to a valid license outside the checkout. The mount below uses the [vendor’s GraphDB 12 layout](https://github.com/Ontotext-AD/graphdb-docker#run). Verify the path for the image you approved.

```bash
docker compose -f testing/docker-compose.yaml run --rm --service-ports fuseki
docker compose -f testing/docker-compose.yaml run --rm --service-ports --volume /absolute/path/graphdb.license:/usr/share/graphdb/conf/graphdb.license:ro graphdb
docker compose -f testing/docker-compose.yaml run --rm robot
```

Use only public or fictional test data on a trusted development machine. Other local processes may reach a loopback listener. The database profiles do not load the checkout, provision credentials or attach a persistent project database. Review any vendor-created volumes separately. Stop a foreground server with Ctrl+C. Treat these services as disposable.
