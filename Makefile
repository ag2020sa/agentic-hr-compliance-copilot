run:
	cd backend && uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

frontend:
	cd frontend_mock && python3 -m http.server 5173

frontend-install:
	cd frontend_mock && npm ci

frontend-e2e: docker-smoke frontend-install
	cd frontend_mock && npm run test:e2e

frontend-demo-artifacts: docker-smoke frontend-install
	cd frontend_mock && npm run capture:demo

docker-up:
	docker compose up --build

docker-smoke:
	docker compose up -d --build
	cd backend && python3 scripts/postgres_smoke_test.py

docker-down:
	docker compose down --remove-orphans

demo:
	cd backend && python3 scripts/demo_runner.py

demo-artifacts:
	cd backend && python3 scripts/export_demo_artifacts.py

demo-screenshots:
	cd backend && python3 scripts/export_demo_screenshots.py

open-recording-kit:
	cd backend && python3 scripts/open_recording_kit.py

compile:
	cd backend && python3 -m compileall app tests scripts

eval:
	cd backend && python3 scripts/run_eval.py

test:
	cd backend && pytest -q

ci: test compile eval

final-check: ci frontend-e2e

portfolio-check: final-check demo-artifacts demo-screenshots frontend-demo-artifacts
