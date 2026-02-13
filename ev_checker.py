#!/usr/bin/env python3
"""EV Checker CLI

A lightweight command-line application to:
1) Book EV service appointments.
2) Calculate fuel/maintenance savings when switching from ICE to EV.

Data is persisted to a local JSON file (appointments.json).
"""

from __future__ import annotations

import argparse
import json
from dataclasses import asdict, dataclass
from datetime import datetime
from pathlib import Path
from typing import List

APPOINTMENTS_DB = Path("appointments.json")


@dataclass
class ServiceAppointment:
    customer_name: str
    vehicle_model: str
    service_type: str
    appointment_date: str
    appointment_time: str


class AppointmentStore:
    def __init__(self, db_path: Path = APPOINTMENTS_DB) -> None:
        self.db_path = db_path

    def _load(self) -> List[ServiceAppointment]:
        if not self.db_path.exists():
            return []

        raw = json.loads(self.db_path.read_text(encoding="utf-8"))
        return [ServiceAppointment(**record) for record in raw]

    def _save(self, appointments: List[ServiceAppointment]) -> None:
        payload = [asdict(a) for a in appointments]
        self.db_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")

    def add(self, appointment: ServiceAppointment) -> None:
        appointments = self._load()
        appointments.append(appointment)
        self._save(appointments)

    def list_all(self) -> List[ServiceAppointment]:
        return self._load()


def validate_date(date_str: str) -> str:
    datetime.strptime(date_str, "%Y-%m-%d")
    return date_str


def validate_time(time_str: str) -> str:
    datetime.strptime(time_str, "%H:%M")
    return time_str


def calculate_savings(
    monthly_miles: float,
    ice_mpg: float,
    fuel_price_per_gallon: float,
    ev_efficiency_kwh_per_mile: float,
    electricity_price_per_kwh: float,
    monthly_ice_maintenance: float,
    monthly_ev_maintenance: float,
) -> dict:
    monthly_ice_fuel_cost = (monthly_miles / ice_mpg) * fuel_price_per_gallon
    monthly_ev_energy_cost = (
        monthly_miles * ev_efficiency_kwh_per_mile * electricity_price_per_kwh
    )

    monthly_ice_total = monthly_ice_fuel_cost + monthly_ice_maintenance
    monthly_ev_total = monthly_ev_energy_cost + monthly_ev_maintenance
    monthly_savings = monthly_ice_total - monthly_ev_total

    return {
        "monthly_ice_cost": round(monthly_ice_total, 2),
        "monthly_ev_cost": round(monthly_ev_total, 2),
        "monthly_savings": round(monthly_savings, 2),
        "yearly_savings": round(monthly_savings * 12, 2),
    }


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="EV Checker application")
    subparsers = parser.add_subparsers(dest="command", required=True)

    book = subparsers.add_parser("book", help="Book a service appointment")
    book.add_argument("--name", required=True, help="Customer name")
    book.add_argument("--model", required=True, help="Vehicle model")
    book.add_argument("--service", required=True, help="Service type")
    book.add_argument(
        "--date",
        required=True,
        type=validate_date,
        help="Appointment date in YYYY-MM-DD format",
    )
    book.add_argument(
        "--time",
        required=True,
        type=validate_time,
        help="Appointment time in HH:MM (24h) format",
    )

    subparsers.add_parser("list", help="List all service appointments")

    savings = subparsers.add_parser("savings", help="Calculate EV savings")
    savings.add_argument("--monthly-miles", required=True, type=float)
    savings.add_argument("--ice-mpg", required=True, type=float)
    savings.add_argument("--fuel-price", required=True, type=float)
    savings.add_argument("--ev-kwh-per-mile", required=True, type=float)
    savings.add_argument("--electricity-price", required=True, type=float)
    savings.add_argument("--ice-maintenance", required=True, type=float)
    savings.add_argument("--ev-maintenance", required=True, type=float)

    return parser


def handle_book(args: argparse.Namespace) -> None:
    store = AppointmentStore()
    appointment = ServiceAppointment(
        customer_name=args.name,
        vehicle_model=args.model,
        service_type=args.service,
        appointment_date=args.date,
        appointment_time=args.time,
    )
    store.add(appointment)
    print("Appointment booked successfully.")


def handle_list() -> None:
    store = AppointmentStore()
    appointments = store.list_all()
    if not appointments:
        print("No appointments found.")
        return

    print("Booked Appointments:")
    for idx, a in enumerate(appointments, start=1):
        print(
            f"{idx}. {a.customer_name} | {a.vehicle_model} | {a.service_type} | "
            f"{a.appointment_date} {a.appointment_time}"
        )


def handle_savings(args: argparse.Namespace) -> None:
    result = calculate_savings(
        monthly_miles=args.monthly_miles,
        ice_mpg=args.ice_mpg,
        fuel_price_per_gallon=args.fuel_price,
        ev_efficiency_kwh_per_mile=args.ev_kwh_per_mile,
        electricity_price_per_kwh=args.electricity_price,
        monthly_ice_maintenance=args.ice_maintenance,
        monthly_ev_maintenance=args.ev_maintenance,
    )

    print("Savings Estimate")
    print(f"Monthly ICE cost: ${result['monthly_ice_cost']}")
    print(f"Monthly EV cost: ${result['monthly_ev_cost']}")
    print(f"Monthly savings: ${result['monthly_savings']}")
    print(f"Yearly savings: ${result['yearly_savings']}")


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()

    if args.command == "book":
        handle_book(args)
    elif args.command == "list":
        handle_list()
    elif args.command == "savings":
        handle_savings(args)


if __name__ == "__main__":
    main()
