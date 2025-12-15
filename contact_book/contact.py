contact_book = {}

def add_contact():
    print("\n--- ADD NEW CONTACT ---")
    name = input("Enter contact's name: ").strip()
    
    if name in contact_book:
        print(f"Error: '{name}' already exists. Try updating instead.")
        return
    
    phone = input("Enter phone number: ")
    email = input("Enter email address: ")
    

    contact_book[name] = {"phone": phone, "email": email}
    print(f"Success! Added '{name}' to your contacts.")

def view_all_contacts():
    print("\n--- All Contacts ---")
    if not contact_book:
        print("Your contact book is empty.")
        return

   
    for name, info in contact_book.items():
        print(f"Name: {name}")
        print(f"  Phone: {info['phone']}")
        print(f"  Email: {info['email']}")
        print("-" * 20)

def search_contact():
   
    print("\n--- Search Contact ---")
    name_to_find = input("Enter the name to search for: ").strip()
    
    
    if name_to_find in contact_book:
        info = contact_book[name_to_find]
        print(f"\nFound Contact:")
        print(f"Name: {name_to_find}")
        print(f"Phone: {info['phone']}")
        print(f"Email: {info['email']}")
    else:
        print(f"Sorry, '{name_to_find}' was not found in your contacts.")

def delete_contact():

    print("\n--- Delete Contact ---")
    name_to_delete = input("Enter the name to delete: ").strip()
    
    if name_to_delete in contact_book:
       
        del contact_book[name_to_delete]
        print(f"Success! '{name_to_delete}' has been deleted.")
    else:
        print(f"Sorry, '{name_to_delete}' was not found.")

def show_menu():
    """Prints the main menu of options."""
    print("\n===== Contact Book Menu =====")
    print("1. Add a new contact")
    print("2. View all contacts")
    print("3. Search for a contact")
    print("4. Delete a contact")
    print("5. Exit")
    print("=============================")
    return input("Please choose an option (1-5): ")


def main():
    while True:
        choice = show_menu()
        
        if choice == '1':
            add_contact()
        elif choice == '2':
            view_all_contacts()
        elif choice == '3':
            search_contact()
        elif choice == '4':
            delete_contact()
        elif choice == '5':
            print("Goodbye!")
            break 
        else:
            print("Invalid choice. Please enter a number between 1 and 5.")

main()
