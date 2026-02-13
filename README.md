# buzzout

EV Checker is a Python CLI application that helps with:

- Booking EV service appointments.
- Listing existing service appointments.
- Calculating monthly/yearly savings when comparing EV vs ICE ownership.

## Run

```bash
python3 ev_checker.py --help
```

## Book an appointment

```bash
python3 ev_checker.py book \
  --name "Alex Doe" \
  --model "Tesla Model 3" \
  --service "Battery Health Check" \
  --date 2026-03-15 \
  --time 10:30
```

## List appointments

```bash
python3 ev_checker.py list
```

## Calculate savings

```bash
python3 ev_checker.py savings \
  --monthly-miles 1000 \
  --ice-mpg 28 \
  --fuel-price 3.9 \
  --ev-kwh-per-mile 0.29 \
  --electricity-price 0.17 \
  --ice-maintenance 80 \
  --ev-maintenance 30
```
