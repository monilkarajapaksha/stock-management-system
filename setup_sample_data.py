"""
Sample Data Setup Script

This script creates sample inventory items and transactions for testing the system.
Run this script to populate the system with test data.
"""

import sys
import os

# Add the modules directory to Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from modules.inventory import create_item, add_item_to_inventory
from modules.transactions import process_purchase, process_sale
from modules.data_manager import initialize_data_files


def setup_sample_data():
    """Create sample inventory items and transactions."""
    print("Setting up sample data...")
    
    # Initialize data files
    initialize_data_files()
    
    # Sample items
    sample_items = [
        {
            'name': 'Arduino Uno R3',
            'category': 'Microcontrollers',
            'price': 25.99,
            'quantity': 0,
            'description': 'Microcontroller board based on ATmega328P',
            'min_stock': 10
        },
        {
            'name': 'Raspberry Pi 4',
            'category': 'Single Board Computers',
            'price': 75.00,
            'quantity': 0,
            'description': '4GB RAM version with quad-core processor',
            'min_stock': 5
        },
        {
            'name': 'LED Strip 5m',
            'category': 'LEDs',
            'price': 12.50,
            'quantity': 0,
            'description': 'RGB LED strip with remote control',
            'min_stock': 8
        },
        {
            'name': 'Servo Motor SG90',
            'category': 'Motors',
            'price': 3.99,
            'quantity': 0,
            'description': 'Micro servo motor 9g',
            'min_stock': 20
        },
        {
            'name': 'Ultrasonic Sensor HC-SR04',
            'category': 'Sensors',
            'price': 2.50,
            'quantity': 0,
            'description': 'Distance measuring sensor',
            'min_stock': 15
        },
        {
            'name': 'Breadboard 830 points',
            'category': 'Prototyping',
            'price': 4.99,
            'quantity': 0,
            'description': 'Solderless breadboard for prototyping',
            'min_stock': 12
        },
        {
            'name': 'Jumper Wires Male-Male',
            'category': 'Wiring',
            'price': 1.99,
            'quantity': 0,
            'description': 'Pack of 40 jumper wires',
            'min_stock': 25
        },
        {
            'name': 'Resistor Kit',
            'category': 'Electronic Components',
            'price': 8.99,
            'quantity': 0,
            'description': 'Assorted resistors 1/4W pack',
            'min_stock': 5
        }
    ]
    
    # Add sample items to inventory
    added_items = []
    for item_data in sample_items:
        item = create_item(
            item_data['name'],
            item_data['category'],
            item_data['price'],
            item_data['quantity'],
            item_data['description'],
            item_data['min_stock']
        )
        
        if add_item_to_inventory(item):
            added_items.append(item)
            print(f"✓ Added: {item['name']} (ID: {item['id']})")
        else:
            print(f"✗ Failed to add: {item_data['name']}")
    
    print(f"\nAdded {len(added_items)} items to inventory.")
    
    # Create sample transactions
    if added_items:
        print("\nCreating sample transactions...")
        
        # Sample purchases (stock in)
        sample_purchases = [
            (added_items[0]['id'], 50, 24.50),  # Arduino Uno R3
            (added_items[1]['id'], 20, 70.00),  # Raspberry Pi 4
            (added_items[2]['id'], 30, 11.00),  # LED Strip
            (added_items[3]['id'], 100, 3.50),  # Servo Motor
            (added_items[4]['id'], 75, 2.25),   # Ultrasonic Sensor
            (added_items[5]['id'], 40, 4.50),   # Breadboard
            (added_items[6]['id'], 60, 1.75),   # Jumper Wires
            (added_items[7]['id'], 15, 8.00),   # Resistor Kit
        ]
        
        for item_id, quantity, unit_price in sample_purchases:
            success, message = process_purchase(item_id, quantity, unit_price, "Initial stock purchase")
            if success:
                print(f"✓ Purchase: {message}")
            else:
                print(f"✗ Purchase failed: {message}")
        
        # Sample sales (stock out)
        sample_sales = [
            (added_items[0]['id'], 5, 25.99),   # Arduino Uno R3
            (added_items[1]['id'], 2, 75.00),   # Raspberry Pi 4
            (added_items[2]['id'], 3, 12.50),   # LED Strip
            (added_items[3]['id'], 15, 3.99),   # Servo Motor
            (added_items[4]['id'], 8, 2.50),    # Ultrasonic Sensor
            (added_items[5]['id'], 5, 4.99),    # Breadboard
            (added_items[6]['id'], 10, 1.99),   # Jumper Wires
            (added_items[7]['id'], 2, 8.99),    # Resistor Kit
        ]
        
        for item_id, quantity, unit_price in sample_sales:
            success, message = process_sale(item_id, quantity, unit_price, "Customer purchase")
            if success:
                print(f"✓ Sale: {message}")
            else:
                print(f"✗ Sale failed: {message}")
    
    print("\n✓ Sample data setup completed!")
    print("You can now run the main application with: python main.py")


if __name__ == "__main__":
    setup_sample_data()
