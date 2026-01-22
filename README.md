# 🏦 Campus ATM Simulation System

A console-based ATM simulation with **persistent user accounts** for university students.

## 🚀 Quick Start

```bash
python3 atm.py
```

## ✨ Features

| Feature | Description |
|---------|-------------|
| 📝 **User Registration** | Create account with username, full name & PIN |
| 🔐 **Secure Login** | Username/account number + hashed PIN authentication |
| 💰 **Balance Inquiry** | View current balance with timestamp |
| 💸 **Cash Withdrawal** | Quick amounts + custom, with validation |
| 💵 **Cash Deposit** | Add funds to your account |
| 💳 **Fund Transfer** | Transfer money to other users |
| 📄 **Mini Statement** | View last 5 transactions |
| 🔑 **Change PIN** | Update your security PIN |
| 🔒 **Account Lockout** | Auto-lock after 3 failed attempts |

## 📁 Data Persistence

User accounts are stored in `accounts.json` with:
- Hashed PINs (SHA-256) for security
- Complete transaction history
- Account state (locked/unlocked)

## 🔒 Security Features

- **PIN Hashing**: Passwords stored as SHA-256 hashes
- **Account Lockout**: 3 failed attempts = locked account
- **Masked Account Numbers**: Only last 4 digits shown

## 📊 Account Defaults

| Setting | Value |
|---------|-------|
| Opening Balance | Rs. 1,000.00 |
| Min Withdrawal | Rs. 100.00 |
| Max Withdrawal | Rs. 50,000.00 |
| Max Login Attempts | 3 |

## 🎓 Programming Concepts

- **Conditionals** (if-else) for validation
- **Loops** (while) for menus
- **File I/O** with JSON persistence
- **Hashing** for security
- **Data Structures** (dictionaries, lists)

---
**Campus Banking Simulation Project** | Educational Purpose
