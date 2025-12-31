"""
Appointment Manager Module
===========================
Manages appointment slots - checking availability, booking, cancellation.

DATA SOURCE: esaal_appointments_db.csv
Columns: date_time, specialization, booking, booking_id, customer_name, customer_email, customer_phone

FUNCTIONALITY:
1. Get available slots (all or filtered by specialization)
2. Book a slot (mark as BOOKED with unique booking_id)
3. Cancel a booking by booking_id
4. Get booking details by booking_id
5. Check if a specific slot is available
"""

import csv
import string
import random
from datetime import datetime
from pathlib import Path
from typing import Optional, List
import shutil

from config import APPOINTMENTS_DB_PATH


# CSV field names - the full structure
CSV_FIELDNAMES = [
    "date_time", 
    "specialization", 
    "booking", 
    "booking_id", 
    "customer_name", 
    "customer_email", 
    "customer_phone"
]


def generate_booking_id() -> str:
    """Generate a unique booking reference ID like 'ESL-A3F7K2'."""
    chars = string.ascii_uppercase + string.digits
    random_part = ''.join(random.choices(chars, k=6))
    return f"ESL-{random_part}"


class AppointmentManager:
    """
    Manages the appointments database (CSV file).
    
    Handles reading available slots, booking appointments, and managing bookings.
    """
    
    def __init__(self, db_path: Optional[Path] = None):
        """Initialize with path to appointments CSV."""
        self.db_path = db_path or APPOINTMENTS_DB_PATH
        
        if not self.db_path.exists():
            raise FileNotFoundError(f"Appointments database not found: {self.db_path}")
        
        # Migrate CSV if needed (add new columns)
        self._migrate_csv_if_needed()
        
        print(f"✅ Appointment Manager initialized")
        print(f"   Database: {self.db_path}")
    
    def _migrate_csv_if_needed(self):
        """Add new columns to CSV if they don't exist."""
        slots = []
        headers = []
        
        with open(self.db_path, "r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            headers = reader.fieldnames or []
            for row in reader:
                if row.get("date_time"):
                    slots.append(row)
        
        # Check if migration needed
        if "booking_id" not in headers:
            print("📦 Migrating CSV to include new booking columns...")
            # Write with new columns
            with open(self.db_path, "w", newline="", encoding="utf-8") as f:
                writer = csv.DictWriter(f, fieldnames=CSV_FIELDNAMES)
                writer.writeheader()
                for slot in slots:
                    # Add missing fields with empty values
                    for field in CSV_FIELDNAMES:
                        if field not in slot:
                            slot[field] = ""
                    writer.writerow({k: slot.get(k, "") for k in CSV_FIELDNAMES})
            print("✅ CSV migration complete")
    
    def _read_all_slots(self) -> List[dict]:
        """Read all slots from the CSV file."""
        slots = []
        with open(self.db_path, "r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                if row.get("date_time"):  # Skip empty rows
                    slots.append(row)
        return slots
    
    def _write_all_slots(self, slots: List[dict]):
        """Write all slots back to the CSV file."""
        # Create backup first
        backup_path = self.db_path.with_suffix(".csv.bak")
        shutil.copy(self.db_path, backup_path)
        
        with open(self.db_path, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=CSV_FIELDNAMES)
            writer.writeheader()
            for slot in slots:
                # Ensure all fields exist
                row = {k: slot.get(k, "") for k in CSV_FIELDNAMES}
                writer.writerow(row)
    
    def get_available_slots(
        self, 
        specialization: Optional[str] = None,
        date: Optional[str] = None
    ) -> List[dict]:
        """
        Get all available (not booked) slots.
        
        Args:
            specialization: Filter by specialization type (optional)
            date: Filter by date YYYY-MM-DD (optional)
            
        Returns:
            List of available slot dictionaries (only future slots)
        """
        slots = self._read_all_slots()
        available = []
        
        # Get current datetime for filtering past slots
        now = datetime.now()
        
        for slot in slots:
            # Skip if already booked
            if slot.get("booking", "").strip().upper() == "BOOKED":
                continue
            
            # Skip past dates/times
            try:
                slot_datetime_str = slot.get("date_time", "")
                slot_datetime = datetime.strptime(slot_datetime_str, "%Y-%m-%d %H:%M")
                if slot_datetime <= now:
                    continue  # Skip past slots
            except (ValueError, TypeError):
                # If we can't parse the date, skip it for safety
                continue
            
            # Filter by specialization if provided
            if specialization:
                slot_spec = slot.get("specialization", "").lower()
                if specialization.lower() not in slot_spec:
                    continue
            
            # Filter by date if provided
            if date:
                slot_date = slot.get("date_time", "").split(" ")[0]
                if date not in slot_date:
                    continue
            
            available.append({
                "date_time": slot["date_time"],
                "specialization": slot["specialization"],
                "formatted": self._format_slot(slot)
            })
        
        return available
    
    def get_specializations(self) -> List[str]:
        """Get list of unique specializations offered."""
        slots = self._read_all_slots()
        specs = set()
        for slot in slots:
            if slot.get("specialization"):
                specs.add(slot["specialization"])
        return sorted(list(specs))
    
    def _format_slot(self, slot: dict) -> str:
        """Format a slot for display to users."""
        try:
            dt = datetime.strptime(slot["date_time"], "%Y-%m-%d %H:%M")
            formatted_date = dt.strftime("%A, %B %d at %I:%M %p")
            return f"{formatted_date} - {slot['specialization']}"
        except:
            return f"{slot['date_time']} - {slot['specialization']}"
    
    def is_slot_available(self, date_time: str, specialization: str) -> bool:
        """
        Check if a specific slot is available.
        
        Args:
            date_time: The date/time string (YYYY-MM-DD HH:MM)
            specialization: The type of consultation
            
        Returns:
            True if available (and in the future), False otherwise
        """
        # First check if the slot is in the past
        try:
            slot_datetime = datetime.strptime(date_time, "%Y-%m-%d %H:%M")
            if slot_datetime <= datetime.now():
                return False  # Past slots are not available
        except (ValueError, TypeError):
            return False  # Invalid date format
        
        slots = self._read_all_slots()
        
        for slot in slots:
            if (slot.get("date_time") == date_time and 
                slot.get("specialization", "").lower() == specialization.lower()):
                return slot.get("booking", "").strip().upper() != "BOOKED"
        
        return False
    
    def find_matching_slot(
        self, 
        specialization: str, 
        date: Optional[str] = None,
        time: Optional[str] = None
    ) -> Optional[dict]:
        """
        Find an available slot matching the criteria.
        
        Args:
            specialization: Type of consultation
            date: Preferred date (YYYY-MM-DD)
            time: Preferred time (e.g., "10:00", "2pm")
            
        Returns:
            Matching slot dict or None
        """
        available = self.get_available_slots(specialization=specialization, date=date)
        
        if not available:
            return None
        
        # If no specific time requested, return first available
        if not time:
            return available[0]
        
        # Try to match time
        time_normalized = self._normalize_time(time)
        
        for slot in available:
            slot_time = slot["date_time"].split(" ")[1] if " " in slot["date_time"] else ""
            if time_normalized and time_normalized in slot_time:
                return slot
        
        # No exact match, return first available
        return available[0]
    
    def _normalize_time(self, time_str: str) -> Optional[str]:
        """Convert various time formats to HH:MM."""
        if not time_str:
            return None
        
        time_str = time_str.lower().strip()
        
        # Handle "2pm", "2:00pm" etc
        import re
        match = re.match(r'(\d{1,2})(?::(\d{2}))?\s*(am|pm)?', time_str)
        if match:
            hour = int(match.group(1))
            minute = match.group(2) or "00"
            period = match.group(3)
            
            if period == "pm" and hour < 12:
                hour += 12
            elif period == "am" and hour == 12:
                hour = 0
            
            return f"{hour:02d}:{minute}"
        
        return None
    
    def book_slot(
        self, 
        date_time: str, 
        specialization: str,
        customer_name: Optional[str] = None,
        customer_email: Optional[str] = None,
        customer_phone: Optional[str] = None
    ) -> dict:
        """
        Book an appointment slot.
        
        Args:
            date_time: The slot's date/time
            specialization: The consultation type
            customer_name: Customer's name
            customer_email: Customer's email
            customer_phone: Customer's phone
            
        Returns:
            dict with booking result, details, and booking_id
        """
        slots = self._read_all_slots()
        
        for slot in slots:
            if (slot.get("date_time") == date_time and 
                slot.get("specialization", "").lower() == specialization.lower()):
                
                if slot.get("booking", "").strip().upper() == "BOOKED":
                    return {
                        "success": False,
                        "error": "This slot is no longer available"
                    }
                
                # Generate unique booking ID
                booking_id = generate_booking_id()
                
                # Ensure uniqueness
                existing_ids = {s.get("booking_id", "") for s in slots}
                while booking_id in existing_ids:
                    booking_id = generate_booking_id()
                
                # Book it with all customer details!
                slot["booking"] = "BOOKED"
                slot["booking_id"] = booking_id
                slot["customer_name"] = customer_name or ""
                slot["customer_email"] = customer_email or ""
                slot["customer_phone"] = customer_phone or ""
                
                self._write_all_slots(slots)
                
                return {
                    "success": True,
                    "booking_id": booking_id,
                    "appointment": {
                        "date_time": date_time,
                        "specialization": specialization,
                        "formatted": self._format_slot(slot),
                        "booking_id": booking_id,
                        "customer_name": customer_name,
                        "customer_email": customer_email,
                        "customer_phone": customer_phone
                    },
                    "message": f"Successfully booked: {self._format_slot(slot)}"
                }
        
        return {
            "success": False,
            "error": "Slot not found"
        }
    
    def get_booking_by_id(self, booking_id: str) -> Optional[dict]:
        """
        Get booking details by booking reference ID.
        
        Args:
            booking_id: The booking reference (e.g., "ESL-A3F7K2")
            
        Returns:
            Booking details dict or None if not found
        """
        # Normalize booking ID (uppercase)
        booking_id = booking_id.upper().strip()
        
        slots = self._read_all_slots()
        
        for slot in slots:
            if slot.get("booking_id", "").upper() == booking_id:
                return {
                    "date_time": slot["date_time"],
                    "specialization": slot["specialization"],
                    "formatted": self._format_slot(slot),
                    "booking_id": slot["booking_id"],
                    "customer_name": slot.get("customer_name", ""),
                    "customer_email": slot.get("customer_email", ""),
                    "customer_phone": slot.get("customer_phone", ""),
                    "status": "BOOKED" if slot.get("booking") == "BOOKED" else "CANCELLED"
                }
        
        return None
    
    def cancel_booking_by_id(self, booking_id: str) -> dict:
        """
        Cancel a booking by its booking reference ID.
        
        Args:
            booking_id: The booking reference (e.g., "ESL-A3F7K2")
            
        Returns:
            dict with cancellation result
        """
        # Normalize booking ID (uppercase)
        booking_id = booking_id.upper().strip()
        
        slots = self._read_all_slots()
        
        for slot in slots:
            if slot.get("booking_id", "").upper() == booking_id:
                if slot.get("booking", "").upper() != "BOOKED":
                    return {
                        "success": False,
                        "error": "This booking has already been cancelled"
                    }
                
                # Get details before clearing
                appointment_details = {
                    "date_time": slot["date_time"],
                    "specialization": slot["specialization"],
                    "formatted": self._format_slot(slot),
                    "customer_name": slot.get("customer_name", "")
                }
                
                # Clear the booking
                slot["booking"] = ""
                slot["booking_id"] = ""
                slot["customer_name"] = ""
                slot["customer_email"] = ""
                slot["customer_phone"] = ""
                
                self._write_all_slots(slots)
                
                return {
                    "success": True,
                    "appointment": appointment_details,
                    "message": f"Booking {booking_id} has been cancelled"
                }
        
        return {
            "success": False,
            "error": f"Booking {booking_id} not found"
        }
    
    def cancel_booking(self, date_time: str, specialization: str) -> dict:
        """Cancel an existing booking by date/time and specialization (legacy method)."""
        slots = self._read_all_slots()
        
        for slot in slots:
            if (slot.get("date_time") == date_time and 
                slot.get("specialization", "").lower() == specialization.lower()):
                
                slot["booking"] = ""
                slot["booking_id"] = ""
                slot["customer_name"] = ""
                slot["customer_email"] = ""
                slot["customer_phone"] = ""
                
                self._write_all_slots(slots)
                
                return {
                    "success": True,
                    "message": f"Booking cancelled: {self._format_slot(slot)}"
                }
        
        return {
            "success": False,
            "error": "Booking not found"
        }


# Singleton instance
_appointment_manager = None

def get_appointment_manager() -> AppointmentManager:
    """Get the singleton AppointmentManager instance."""
    global _appointment_manager
    if _appointment_manager is None:
        _appointment_manager = AppointmentManager()
    return _appointment_manager


if __name__ == "__main__":
    print("=" * 60)
    print("Appointment Manager - Test")
    print("=" * 60)
    
    manager = get_appointment_manager()
    
    # Show available specializations
    specs = manager.get_specializations()
    print(f"\n📋 Available specializations: {specs}")
    
    # Show all available slots
    available = manager.get_available_slots()
    print(f"\n📅 Available slots ({len(available)} total):")
    for slot in available[:5]:  # Show first 5
        print(f"   - {slot['formatted']}")
    
    # Test booking with ID
    print("\n🧪 Testing booking with ID generation...")
    result = manager.book_slot(
        date_time="2026-01-10 09:00",
        specialization="General Medical Consultation",
        customer_name="Test User",
        customer_email="test@example.com",
        customer_phone="+1234567890"
    )
    print(f"   Booking result: {result}")
    
    if result.get("success"):
        booking_id = result["booking_id"]
        print(f"\n🔍 Looking up booking {booking_id}...")
        booking = manager.get_booking_by_id(booking_id)
        print(f"   Found: {booking}")
        
        print(f"\n❌ Cancelling booking {booking_id}...")
        cancel_result = manager.cancel_booking_by_id(booking_id)
        print(f"   Cancel result: {cancel_result}")
