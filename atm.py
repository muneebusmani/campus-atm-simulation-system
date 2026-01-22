#!/usr/bin/python
"""
Campus ATM Simulation System
-----------------------------
A console-based ATM simulation for university students.
Features persistent user accounts with JSON storage.
Demonstrates fundamental programming concepts: conditionals, loops, and file I/O.
"""

import json
import os
import hashlib
from datetime import datetime
from pathlib import Path

# ==================== CONSTANTS ====================
DATA_FILE = Path(__file__).parent / "accounts.json"
MAX_LOGIN_ATTEMPTS = 3
MAX_WITHDRAWAL_LIMIT = 50000.00
MIN_WITHDRAWAL_AMOUNT = 100.00
INITIAL_BALANCE = 1000.00  # New account starting balance

# ==================== DATA MANAGEMENT ====================


def load_accounts():
    """Load user accounts from JSON file."""
    if DATA_FILE.exists():
        try:
            with open(DATA_FILE, "r") as f:
                return json.load(f)
        except (json.JSONDecodeError, IOError):
            return {}
    return {}


def save_accounts(accounts):
    """Save user accounts to JSON file."""
    with open(DATA_FILE, "w") as f:
        json.dump(accounts, f, indent=2)


def hash_pin(pin):
    """Hash PIN for secure storage (simulated bank security)."""
    return hashlib.sha256(pin.encode()).hexdigest()


def generate_account_number():
    """Generate a unique 10-digit account number."""
    accounts = load_accounts()
    import random

    while True:
        # Format: 2026 + 6 random digits (campus bank format)
        acc_num = f"2026{random.randint(100000, 999999)}"
        if acc_num not in accounts:
            return acc_num


# ==================== UTILITY FUNCTIONS ====================


def clear_screen():
    """Clear the console screen for better UX."""
    os.system("cls" if os.name == "nt" else "clear")


def print_header():
    """Display the ATM header banner."""
    print("=" * 56)
    print("          🏦 CAMPUS ATM SIMULATION SYSTEM 🏦")
    print("                University Banking Portal")
    print("=" * 56)


def print_divider():
    """Print a visual divider."""
    print("-" * 56)


def get_current_datetime():
    """Get formatted current date and time."""
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def get_date_only():
    """Get formatted date only."""
    return datetime.now().strftime("%Y-%m-%d")


def mask_account_number(acc_num):
    """Mask account number for security (show last 4 digits)."""
    return f"******{acc_num[-4:]}"


# ==================== USER REGISTRATION ====================


def register_new_user():
    """Register a new user account."""
    clear_screen()
    print_header()
    print("\n📝 NEW ACCOUNT REGISTRATION")
    print_divider()

    accounts = load_accounts()

    # Get full name
    print("\n👤 Personal Information")
    full_name = input("   Enter your full name: ").strip()
    if not full_name or len(full_name) < 3:
        print("\n❌ Invalid name. Must be at least 3 characters.")
        input("\nPress Enter to continue...")
        return None

    # Get username
    print("\n🔤 Create Username")
    username = input("   Choose a username (min 4 chars): ").strip().lower()

    if len(username) < 4:
        print("\n❌ Username must be at least 4 characters.")
        input("\nPress Enter to continue...")
        return None

    if not username.isalnum():
        print("\n❌ Username must contain only letters and numbers.")
        input("\nPress Enter to continue...")
        return None

    # Check if username exists
    for acc_num, acc_data in accounts.items():
        if acc_data.get("username", "").lower() == username:
            print("\n❌ Username already exists. Please choose another.")
            input("\nPress Enter to continue...")
            return None

    # Create PIN
    print("\n🔐 Create Security PIN")
    pin = input("   Enter a 4-digit PIN: ").strip()

    if len(pin) != 4 or not pin.isdigit():
        print("\n❌ PIN must be exactly 4 digits.")
        input("\nPress Enter to continue...")
        return None

    confirm_pin = input("   Confirm your PIN: ").strip()

    if pin != confirm_pin:
        print("\n❌ PINs do not match.")
        input("\nPress Enter to continue...")
        return None

    # Generate account number
    account_number = generate_account_number()

    # Create account
    accounts[account_number] = {
        "username": username,
        "full_name": full_name,
        "pin_hash": hash_pin(pin),
        "balance": INITIAL_BALANCE,
        "created_date": get_date_only(),
        "transactions": [
            {
                "type": "Account Created",
                "amount": INITIAL_BALANCE,
                "balance": INITIAL_BALANCE,
                "datetime": get_current_datetime(),
                "description": "Welcome bonus credit",
            }
        ],
        "is_locked": False,
        "failed_attempts": 0,
    }

    save_accounts(accounts)

    # Success message
    print("\n" + "=" * 56)
    print("        ✅ ACCOUNT CREATED SUCCESSFULLY!")
    print("=" * 56)
    print(f"\n   👤 Name: {full_name}")
    print(f"   🔤 Username: {username}")
    print(f"   🏦 Account Number: {account_number}")
    print(f"   💰 Opening Balance: Rs. {INITIAL_BALANCE:,.2f}")
    print(f"   📅 Created: {get_date_only()}")
    print("\n   ⚠️  Please save your account number securely!")
    print("=" * 56)

    input("\nPress Enter to continue to login...")
    return account_number


# ==================== USER AUTHENTICATION ====================


def authenticate_user():
    """
    Authenticate user with username/account number and PIN.
    Returns account number if successful, None otherwise.
    """
    accounts = load_accounts()

    print("\n🔐 USER LOGIN")
    print_divider()

    # Get identifier (username or account number)
    identifier = input("   Enter Username or Account Number: ").strip().lower()

    # Find account
    account_number = None

    # Check if it's an account number
    if identifier in accounts:
        account_number = identifier
    else:
        # Search by username
        for acc_num, acc_data in accounts.items():
            if acc_data.get("username", "").lower() == identifier:
                account_number = acc_num
                break

    if not account_number:
        print("\n❌ Account not found.")
        input("\nPress Enter to continue...")
        return None

    account = accounts[account_number]

    # Check if account is locked
    if account.get("is_locked", False):
        print("\n🚫 This account is locked due to multiple failed attempts.")
        print("   Please visit the bank branch to unlock your account.")
        input("\nPress Enter to continue...")
        return None

    # PIN verification with attempt tracking
    attempts = account.get("failed_attempts", 0)
    remaining = MAX_LOGIN_ATTEMPTS - attempts

    if remaining <= 0:
        account["is_locked"] = True
        save_accounts(accounts)
        print("\n🚫 Account locked. Please visit the bank branch.")
        input("\nPress Enter to continue...")
        return None

    pin = input(f"   Enter your PIN ({remaining} attempts remaining): ")

    if hash_pin(pin) == account["pin_hash"]:
        # Reset failed attempts on successful login
        account["failed_attempts"] = 0
        save_accounts(accounts)

        print(f"\n✅ Welcome back, {account['full_name']}!")
        input("\nPress Enter to continue...")
        return account_number
    else:
        # Increment failed attempts
        account["failed_attempts"] = attempts + 1

        if account["failed_attempts"] >= MAX_LOGIN_ATTEMPTS:
            account["is_locked"] = True
            save_accounts(accounts)
            print("\n🚫 Maximum attempts exceeded. Account has been locked.")
            print("   Please visit the bank branch to unlock your account.")
        else:
            save_accounts(accounts)
            remaining = MAX_LOGIN_ATTEMPTS - account["failed_attempts"]
            print(f"\n❌ Incorrect PIN. {remaining} attempts remaining.")

        input("\nPress Enter to continue...")
        return None


# ==================== BANKING OPERATIONS ====================


def check_balance(account_number):
    """Display the current account balance."""
    accounts = load_accounts()
    account = accounts[account_number]

    clear_screen()
    print_header()
    print("\n💰 BALANCE INQUIRY")
    print_divider()
    print(f"\n   👤 Account Holder: {account['full_name']}")
    print(f"   🏦 Account: {mask_account_number(account_number)}")
    print_divider()
    print(f"\n   💵 Available Balance: Rs. {account['balance']:,.2f}")
    print(f"\n   📅 Date/Time: {get_current_datetime()}")
    print_divider()

    # Record transaction
    account["transactions"].append(
        {
            "type": "Balance Inquiry",
            "amount": None,
            "balance": account["balance"],
            "datetime": get_current_datetime(),
            "description": "Balance check",
        }
    )
    save_accounts(accounts)

    input("\nPress Enter to continue...")


def withdraw_cash(account_number):
    """Handle cash withdrawal with validation."""
    accounts = load_accounts()
    account = accounts[account_number]

    clear_screen()
    print_header()
    print("\n💸 CASH WITHDRAWAL")
    print_divider()
    print(f"   👤 Account: {mask_account_number(account_number)}")
    print(f"   💵 Available: Rs. {account['balance']:,.2f}")
    print(f"   📊 Daily Limit: Rs. {MAX_WITHDRAWAL_LIMIT:,.2f}")
    print_divider()

    # Quick withdrawal options
    print("\n📋 Quick Withdrawal:")
    print("   [1] Rs. 500        [4] Rs. 5,000")
    print("   [2] Rs. 1,000      [5] Rs. 10,000")
    print("   [3] Rs. 2,000      [6] Custom Amount")
    print("   [0] Cancel")

    choice = input("\nSelect option: ")

    amount_map = {"1": 500, "2": 1000, "3": 2000, "4": 5000, "5": 10000}

    if choice == "0":
        print("\n⚠️  Transaction cancelled.")
        input("Press Enter to continue...")
        return

    if choice in amount_map:
        amount = amount_map[choice]
    elif choice == "6":
        try:
            amount = float(input("\nEnter amount: Rs. "))
        except ValueError:
            print("\n❌ Invalid amount.")
            input("Press Enter to continue...")
            return
    else:
        print("\n❌ Invalid option.")
        input("Press Enter to continue...")
        return

    # Validations
    if amount < MIN_WITHDRAWAL_AMOUNT:
        print(f"\n❌ Minimum withdrawal: Rs. {MIN_WITHDRAWAL_AMOUNT:,.2f}")
        input("Press Enter to continue...")
        return

    if amount > MAX_WITHDRAWAL_LIMIT:
        print(f"\n❌ Daily limit exceeded: Rs. {MAX_WITHDRAWAL_LIMIT:,.2f}")
        input("Press Enter to continue...")
        return

    if amount > account["balance"]:
        print("\n❌ Insufficient balance!")
        print(f"   Requested: Rs. {amount:,.2f}")
        print(f"   Available: Rs. {account['balance']:,.2f}")
        input("\nPress Enter to continue...")
        return

    # Process withdrawal
    account["balance"] -= amount

    account["transactions"].append(
        {
            "type": "Withdrawal",
            "amount": -amount,
            "balance": account["balance"],
            "datetime": get_current_datetime(),
            "description": "ATM Cash Withdrawal",
        }
    )
    save_accounts(accounts)

    print("\n" + "=" * 56)
    print("           ✅ WITHDRAWAL SUCCESSFUL!")
    print("=" * 56)
    print(f"\n   💸 Amount Withdrawn: Rs. {amount:,.2f}")
    print(f"   💵 New Balance: Rs. {account['balance']:,.2f}")
    print(f"   📅 Date/Time: {get_current_datetime()}")
    print("\n   💵 Please collect your cash from the dispenser.")
    print("=" * 56)

    input("\nPress Enter to continue...")


def deposit_cash(account_number):
    """Handle cash deposit."""
    accounts = load_accounts()
    account = accounts[account_number]

    clear_screen()
    print_header()
    print("\n💵 CASH DEPOSIT")
    print_divider()
    print(f"   👤 Account: {mask_account_number(account_number)}")
    print(f"   💵 Current Balance: Rs. {account['balance']:,.2f}")
    print_divider()

    print("\n📋 Quick Deposit:")
    print("   [1] Rs. 500        [4] Rs. 5,000")
    print("   [2] Rs. 1,000      [5] Rs. 10,000")
    print("   [3] Rs. 2,000      [6] Custom Amount")
    print("   [0] Cancel")

    choice = input("\nSelect option: ")

    amount_map = {"1": 500, "2": 1000, "3": 2000, "4": 5000, "5": 10000}

    if choice == "0":
        print("\n⚠️  Transaction cancelled.")
        input("Press Enter to continue...")
        return

    if choice in amount_map:
        amount = amount_map[choice]
    elif choice == "6":
        try:
            amount = float(input("\nEnter amount: Rs. "))
        except ValueError:
            print("\n❌ Invalid amount.")
            input("Press Enter to continue...")
            return
    else:
        print("\n❌ Invalid option.")
        input("Press Enter to continue...")
        return

    if amount <= 0:
        print("\n❌ Amount must be greater than zero.")
        input("Press Enter to continue...")
        return

    # Process deposit
    account["balance"] += amount

    account["transactions"].append(
        {
            "type": "Deposit",
            "amount": amount,
            "balance": account["balance"],
            "datetime": get_current_datetime(),
            "description": "ATM Cash Deposit",
        }
    )
    save_accounts(accounts)

    print("\n" + "=" * 56)
    print("            ✅ DEPOSIT SUCCESSFUL!")
    print("=" * 56)
    print(f"\n   💵 Amount Deposited: Rs. {amount:,.2f}")
    print(f"   💰 New Balance: Rs. {account['balance']:,.2f}")
    print(f"   📅 Date/Time: {get_current_datetime()}")
    print("=" * 56)

    input("\nPress Enter to continue...")


def print_mini_statement(account_number):
    """Print mini-statement showing recent transactions."""
    accounts = load_accounts()
    account = accounts[account_number]

    clear_screen()
    print_header()
    print("\n📄 MINI STATEMENT")
    print_divider()
    print(f"   👤 {account['full_name']}")
    print(f"   🏦 Account: {mask_account_number(account_number)}")
    print(f"   📅 Statement Date: {get_current_datetime()}")
    print_divider()

    transactions = account.get("transactions", [])

    if not transactions:
        print("\n   No transactions found.")
    else:
        print("\n   Last 5 Transactions:")
        print("   " + "-" * 50)

        # Show last 5 transactions (excluding balance inquiries)
        display_txns = [t for t in transactions if t["type"] != "Balance Inquiry"][-5:]

        for txn in display_txns:
            amount_str = ""
            if txn["amount"]:
                sign = "+" if txn["amount"] > 0 else ""
                amount_str = f"Rs. {sign}{txn['amount']:,.2f}"

            print(f"\n   📌 {txn['type']}")
            print(f"      {txn['datetime']}")
            if amount_str:
                print(f"      Amount: {amount_str}")
            print(f"      Balance: Rs. {txn['balance']:,.2f}")

        print("\n   " + "-" * 50)

    print(f"\n   💰 Current Balance: Rs. {account['balance']:,.2f}")
    print("=" * 56)

    input("\nPress Enter to continue...")


def change_pin(account_number):
    """Allow user to change their PIN."""
    accounts = load_accounts()
    account = accounts[account_number]

    clear_screen()
    print_header()
    print("\n🔑 CHANGE PIN")
    print_divider()

    # Verify current PIN
    current_pin = input("   Enter current PIN: ")

    if hash_pin(current_pin) != account["pin_hash"]:
        print("\n❌ Incorrect current PIN.")
        input("Press Enter to continue...")
        return

    # Get new PIN
    new_pin = input("   Enter new 4-digit PIN: ")

    if len(new_pin) != 4 or not new_pin.isdigit():
        print("\n❌ PIN must be exactly 4 digits.")
        input("Press Enter to continue...")
        return

    # Confirm new PIN
    confirm_pin = input("   Confirm new PIN: ")

    if new_pin != confirm_pin:
        print("\n❌ PINs do not match.")
        input("Press Enter to continue...")
        return

    # Update PIN
    account["pin_hash"] = hash_pin(new_pin)
    account["transactions"].append(
        {
            "type": "PIN Changed",
            "amount": None,
            "balance": account["balance"],
            "datetime": get_current_datetime(),
            "description": "Security PIN updated",
        }
    )
    save_accounts(accounts)

    print("\n✅ PIN changed successfully!")
    input("Press Enter to continue...")


def transfer_funds(account_number):
    """Transfer funds to another account."""
    accounts = load_accounts()
    account = accounts[account_number]

    clear_screen()
    print_header()
    print("\n💳 FUND TRANSFER")
    print_divider()
    print(f"   💵 Your Balance: Rs. {account['balance']:,.2f}")
    print_divider()

    # Get recipient
    recipient_id = (
        input("\n   Enter recipient's Username or Account Number: ").strip().lower()
    )

    # Find recipient account
    recipient_acc_num = None

    if recipient_id in accounts and recipient_id != account_number:
        recipient_acc_num = recipient_id
    else:
        for acc_num, acc_data in accounts.items():
            if (
                acc_data.get("username", "").lower() == recipient_id
                and acc_num != account_number
            ):
                recipient_acc_num = acc_num
                break

    if not recipient_acc_num:
        print("\n❌ Recipient account not found.")
        input("Press Enter to continue...")
        return

    recipient = accounts[recipient_acc_num]
    print(f"\n   📤 Sending to: {recipient['full_name']}")
    print(f"   🏦 Account: {mask_account_number(recipient_acc_num)}")

    # Get amount
    try:
        amount = float(input("\n   Enter amount to transfer: Rs. "))
    except ValueError:
        print("\n❌ Invalid amount.")
        input("Press Enter to continue...")
        return

    if amount <= 0:
        print("\n❌ Amount must be greater than zero.")
        input("Press Enter to continue...")
        return

    if amount > account["balance"]:
        print("\n❌ Insufficient balance!")
        input("Press Enter to continue...")
        return

    # Confirm transfer
    confirm = input(
        f"\n   Transfer Rs. {amount:,.2f} to {recipient['full_name']}? (y/n): "
    ).lower()

    if confirm != "y":
        print("\n⚠️  Transfer cancelled.")
        input("Press Enter to continue...")
        return

    # Process transfer
    account["balance"] -= amount
    recipient["balance"] += amount

    timestamp = get_current_datetime()

    # Sender transaction
    account["transactions"].append(
        {
            "type": "Transfer Out",
            "amount": -amount,
            "balance": account["balance"],
            "datetime": timestamp,
            "description": f"Transfer to {recipient['full_name']}",
        }
    )

    # Recipient transaction
    recipient["transactions"].append(
        {
            "type": "Transfer In",
            "amount": amount,
            "balance": recipient["balance"],
            "datetime": timestamp,
            "description": f"Transfer from {account['full_name']}",
        }
    )

    save_accounts(accounts)

    print("\n" + "=" * 56)
    print("           ✅ TRANSFER SUCCESSFUL!")
    print("=" * 56)
    print(f"\n   💸 Amount: Rs. {amount:,.2f}")
    print(f"   📤 To: {recipient['full_name']}")
    print(f"   💵 Your New Balance: Rs. {account['balance']:,.2f}")
    print(f"   📅 Date/Time: {timestamp}")
    print("=" * 56)

    input("\nPress Enter to continue...")


# ==================== MENU SYSTEM ====================


def display_main_menu(account_number):
    """Display the main ATM menu."""
    accounts = load_accounts()
    account = accounts[account_number]

    clear_screen()
    print_header()
    print(f"\n   👤 Welcome, {account['full_name']}")
    print(f"   🏦 Account: {mask_account_number(account_number)}")
    print("\n📌 MAIN MENU")
    print_divider()
    print("   [1] 💰 Balance Inquiry")
    print("   [2] 💸 Cash Withdrawal")
    print("   [3] 💵 Cash Deposit")
    print("   [4] 💳 Fund Transfer")
    print("   [5] 📄 Mini Statement")
    print("   [6] 🔑 Change PIN")
    print("   [0] 🚪 Logout")
    print_divider()

    return input("Select option (0-6): ")


def display_welcome_screen():
    """Display the welcome/login screen."""
    clear_screen()
    print_header()
    print("\n📌 WELCOME")
    print_divider()
    print("   [1] 🔐 Login to Account")
    print("   [2] 📝 Register New Account")
    print("   [0] 🚪 Exit")
    print_divider()

    return input("Select option (0-2): ")


# ==================== MAIN FUNCTION ====================


def main():
    """Main function to run the ATM simulation."""

    while True:
        choice = display_welcome_screen()

        if choice == "1":
            # Login
            clear_screen()
            print_header()
            account_number = authenticate_user()

            if account_number:
                # Logged in - show main menu
                while True:
                    menu_choice = display_main_menu(account_number)

                    if menu_choice == "1":
                        check_balance(account_number)
                    elif menu_choice == "2":
                        withdraw_cash(account_number)
                    elif menu_choice == "3":
                        deposit_cash(account_number)
                    elif menu_choice == "4":
                        transfer_funds(account_number)
                    elif menu_choice == "5":
                        print_mini_statement(account_number)
                    elif menu_choice == "6":
                        change_pin(account_number)
                    elif menu_choice == "0":
                        clear_screen()
                        print_header()
                        print("\n" + "=" * 56)
                        print("     🙏 Thank you for using Campus ATM!")
                        print("        Please remove your card.")
                        print("=" * 56)
                        print(f"\n   Session ended: {get_current_datetime()}")
                        print("=" * 56)
                        input("\nPress Enter to continue...")
                        break
                    else:
                        print("\n❌ Invalid option.")
                        input("Press Enter to continue...")

        elif choice == "2":
            # Register new account
            register_new_user()

        elif choice == "0":
            # Exit
            clear_screen()
            print_header()
            print("\n" + "=" * 56)
            print("        🙏 Thank you for visiting Campus ATM!")
            print("             Have a great day!")
            print("=" * 56 + "\n")
            break

        else:
            print("\n❌ Invalid option.")
            input("Press Enter to continue...")


if __name__ == "__main__":
    main()
