# Build all services
run:
	python3 manage.py runserver 3000

# Run django makemigrations.
migrations:
	python3 manage.py makemigrations

# Run django migrate.
migrate:
	python3 manage.py migrate

lint:
	flake8 brands licenses products users

fmt:
	black brands licenses products users

purge:
	python3 manage.py flush --no-input

