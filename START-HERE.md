# RetailIQ lab kit | Forward Deployed Engineering

This kit goes with the book *Forward Deployed Engineering*. The book explains the ideas. This file lists the commands, week by week. Use the day numbers in either one. This folder contains only synthetic data and teaching examples.

New to programming? Read the chapters *Set up your computer* and *Day 0* in the book before you start here.

## Day 1 | Ten-minute start

1. Extract the entire ZIP to a writable directory. Open that directory in VS Code or a terminal. You should see first_day.py and data together.
2. Use Python 3.12 or 3.13. Check with python --version. On Windows you can substitute py for python. On macOS or Linux use python3 if needed. No packages are required today.
3. Run **python first_day.py**. The first NotImplementedError is the exercise. Edit the two functions, save and run again. Three lines must total 2,000 cents. Hint: csv.DictReader delivers strings. See the first two functions in key/sales.py only after trying.
4. The check in first_day.py tests YOUR code. The supplied unit tests below test the KEY until you adapt the imports to your own module. Make a separate folder for your work. Save your decisions, tests, output and open questions as evidence.
5. All commands below start in this same root directory. Run modules using -m as shown. All internal testing can stay local. Never use real employer or client data, personal keys or production systems.

## Week 1 | Reference checks

    python -m unittest -v test_core
    python -m key.sales
    python -m key.sales data/sales.csv
    python generate.py

The generator recreates only data/sales.csv and data/daily.csv. Copy them before changing test inputs. First shift uses a separate eight-row teaching example with five accepted rows, one exact repeat and two invalid rows. The reference skips invalid rows and stops on conflicting payloads. Use two terminals or a simple text diff to compare your result with the reference.

## Python packages for later weeks

Create an isolated environment once. These Windows PowerShell commands avoid changing the script execution policy. Run the PATH line again in each new terminal.

    python -m venv .venv
    $env:Path = "$PWD\.venv\Scripts;$env:Path"
    python -m pip --version

On macOS or Linux run python3 -m venv .venv then source .venv/bin/activate. Confirm that pip points inside .venv. Install only the group needed for the current week. Python packages, model files, a Java runtime and container images require an initial download. Record your installed versions with python -m pip freeze. No paid cloud API or scheduled jobs are needed.

## Week 2 | PostgreSQL

Use a local PostgreSQL installation with psql or the query tool in pgAdmin. Use a fresh empty practice database. With a local role allowed to create a database, run these in sequence. Add your local connection flags if necessary. In pgAdmin create retailiq_lab first and open each file in its query tool instead.

    createdb retailiq_lab
    psql -X -v ON_ERROR_STOP=1 -d retailiq_lab -f sql/01_scale.sql
    psql -X -v ON_ERROR_STOP=1 -d retailiq_lab -f sql/02_measure.sql
    psql -X -v ON_ERROR_STOP=1 -d retailiq_lab -f sql/03_tune.sql
    psql -X -v ON_ERROR_STOP=1 -d retailiq_lab -f sql/02_measure.sql

The first script creates schema fde once, generates one million synthetic lines with SKU numbers unrelated to the bakery labels, creates a daily view and demonstrates a rolled-back reservation. Use a new empty database if you want to recreate it. Execute 02 four times per condition. For attribution run 03 one statement at a time and use its range query for Q3. Prefix table names with fde. outside those scripts. Q1 latest orders, Q2 SKU history, Q3 date range, Q4 aggregate by pair, Q5 selected high-value lines. Preserve returned row sets by separately running each SELECT without EXPLAIN.

## Weeks 3 and 4 | Inventory and architecture

    python -m pip install -r requirements-api.txt
    python -m pytest -q
    $env:READER = [guid]::NewGuid().ToString()
    $env:WRITER = [guid]::NewGuid().ToString()
    python -m uvicorn key.api:app --host 127.0.0.1 --port 8000

These variables are temporary demo values. On other shells set READER and WRITER to two different, temporary, locally generated random strings. Open http://127.0.0.1:8000/docs and use X-Key. You can print the temporary values locally in that terminal before launching the server. Do not record the secrets. Ctrl+C stops it. Use one worker only.

For Redis, stop the direct process and run **docker compose up --build** in the same terminal with the variables still set. The sample exposes only port 8000 on loopback. In a second shell with the demo environment configured use **docker compose stop cache** to test fallback. Afterward run **docker compose down** in the original lab directory. Prefer an existing eligible local container engine. No container subscription is required for the direct Python exercise.

The in-memory API is deliberately limited. Redis caches reads for five seconds. Restarting the API can leave stale values behind and resets the stock and replay map. The log callback is best effort. Your assignment is to add a durable reservation transaction, worker handoff, scoped identities and failure tests. Use templates/decisions.md to defend your architecture. The million-account scenario is hypothetical.

## Weeks 5 and 6 | Data and distributed work

    python -m pip install -r requirements-data.txt
    python -m key.pipeline
    java -version
    python -m pip install pyspark==4.0.1
    python -m key.scale 100000
    python -m key.scale 10000000

The local reference uses Python 3.13 and a JDK 17 for Spark. Set JAVA_HOME to the JDK directory if necessary. Use a short writable local path for TEMP and TMP if a Windows Spark launcher cannot create its files. The range lab uses JVM expressions. The script sets SPARK_LOCAL_HOSTNAME to localhost, because Spark rejects computer names that contain an underscore. It builds a new query for every timed trial so that Spark cannot reuse shuffle files from an earlier one. It generates numbers in memory, keeps only 13 aggregate groups and needs no ten-million-row download. Do not call collect on the full fact table. Adjust row count to your hardware. Use templates/benchmarks.csv.

The daily pipeline writes out/gold.parquet and out/audit.json. All 672 rows must reconcile against 1344 event lines, 22,063 units and 7,264,400 cents. A fresh folder prevents stale results from masking a failure.

## Weeks 7 and 8 | Databricks and streaming

Follow Days 43 to 49. Import databricks/retailiq.py into a personal Databricks Free Edition workspace as a source notebook. Run only the first code cell. Check the printed catalog and schema before loading the two large CSVs as raw_sales and raw_daily. Use an unused retailiq_course_v1 schema. This notebook creates and replaces named demo tables there. Stop if it already contains someone else's work. Leave daily.csv and sales.csv untouched for these exact assertions. This is a managed workspace exercise. Never run the notebook as a plain Python script.

    python -m key.replay
    python -m key.portable_stream
    python -m key.portable_stream
    python -m key.stream

The first three commands use standard Python. The last command is the separate Spark Structured Streaming version. On a compatible Linux environment with a JDK and PySpark it reads tiny JSON batches, writes a SQLite ledger and uses a persistent checkpoint. For Windows NativeIO errors, use a Linux environment such as WSL with its own Python environment and JDK, or continue with the tested portable version. Avoid unverified Hadoop binaries. Use a fresh lab copy for every new failure scenario. Never erase checkpoints belonging to another job. The portable version simulates the replay boundary only. It is not a Kafka or Spark deployment.

## Week 9 | Forecast and evaluation

    python -m key.pipeline
    python -m key.model
    python -m unittest -v test_evidence

The reference uses store A croissants only. The prediction date is frozen at 23 November 2026. The 112 history dates precede it. The output is a batch forecast in out/plan.json. Reference setup produced 35 projected sales and six trays assuming four carryover units. Small differences across versions are possible. Record exact feature definitions and package versions. The mean, lag-seven and forest compete on validation, then receive final test scores. Keep new experiments independent of the final test period.

Optional MLflow tracking runs locally.

    python -m pip install mlflow
    python -m key.model --track
    mlflow ui --backend-store-uri sqlite:///out/tracking.db --host 127.0.0.1

This logs parameters, metrics and a report. Add a model artifact and schema as your extension. No remote account is involved.

## Week 10 | Evidence and tools

    python -m key.assistant "How many croissants should I bake tomorrow?"
    python -m key.assistant "Highest waste last week"
    python -m key.evaluate
    python -m pip install "mcp>=1.12,<2"
    python -m key.mcp_check

The first three commands exercise a keyword baseline. Its scope checks are deliberately incomplete. Treat every response as training output. The MCP smoke test starts a local stdio server, lists two read-only functions and calls both. Run it from this directory. Commands that read a plan require the Week 9 output.

Optional local RAG requires a running local Ollama installation, an embedding model and a chat model compatible with your machine and licences. For example, if available in your installation, use the following local models. Their initial downloads can be large. Set the environment variables to the exact installed names.

    ollama pull embeddinggemma
    ollama pull gemma3:1b
    $env:EMBED_MODEL = "embeddinggemma"
    $env:CHAT_MODEL = "gemma3:1b"
    python -m key.local_rag "How many units fit a croissant tray?"

The optional module requests local embeddings and exact policy quotations. It has an illustrative threshold, no write tools and no paid API. Handle transport, invalid JSON, denied scope and low relevance in your exercise. A matching quote is insufficient proof of relevance. On smaller machines use the vector arithmetic and lexical comparison on Days 65 and 66.

## Week 11 | Review screen

Install the API and data groups. After building the plan start a local API.

    python -m uvicorn key.dashboard:app --host 127.0.0.1 --port 8001

Visit http://127.0.0.1:8001/brief for the JSON. In another terminal with a supported Node.js LTS release, create a fresh project. In PowerShell use npx.cmd and npm.cmd if your shell blocks the PowerShell wrappers.

    npx create-next-app@latest retailiq-ui --ts --app --use-npm --yes

Replace only the newly generated app/page.tsx or src/app/page.tsx with ui/page.tsx from this kit. Run the following in that new project.

    npm run dev -- --hostname 127.0.0.1

Open http://127.0.0.1:3000. The server component calls the loopback API. Stop it to test the unavailable state. The kit is a starting point for one synthetic decision. Your extensions include persistent stock, managed-table export, a separate waste model, interactive evidence, a stale-data check, monitoring and end-to-end deployment. Keep the reference local. Do not publish this demo as an authenticated production service.

## Weeks 12 and 13 | Evidence

Use templates/ for the ten interview drills, five scorecards, five stories and role matrix. Rehearse with a timer and answer without notes before comparing your work. Include only work you personally completed in public material. Keep private data, credentials, caches, databases, MLflow logs and local virtual environments out of any repository. No CI workflow, account registration, portfolio publication or application submission is performed by this course.
