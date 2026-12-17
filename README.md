# Kohla

Addresses and delivery tracking for places with no street address, starting in Lesotho.

Many homes and shops in Lesotho have no street address. Kohla gives every place a short code, a GPS pin, and landmark directions, so couriers can find it.

![Kohla deliveries](docs/Screenshot.png)

## Features
- Register a place and get a Kohla code (e.g. `HIG-3661`)
- Look up a place by code or landmark words
- Community verification: confirm or report a place, with a trust label (New, Verified, Trusted)
- Create a delivery to a Kohla code and get a tracking ID
- Courier page with one-tap status updates
- Delivery is confirmed with a recipient PIN
- Business dashboard: totals, status counts, average delivery time, busiest places
- CSV export of deliveries

## Run it locally
You need Python 3 only. No installs.

    git clone https://github.com/Boitumelo-bit-05/kohla.git
    cd kohla
    python3 server.py

Then open http://localhost:8000

## Roadmap
- Docker container
- Deployment on AWS, defined with Terraform
- CI pipeline with GitHub Actions
- User accounts, API keys, and rate limiting
- WhatsApp and SMS lookup

## Tech
Python standard library, JSON storage, plain HTML/CSS/JavaScript.