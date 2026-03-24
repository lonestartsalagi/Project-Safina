from functions.get_file_content import get_file_content

print("Test 1: lorem.txt (should truncate)")
result = get_file_content("calculator", "lorem.txt")
print("Length:", len(result))
print("Ends with:", result[-80:])
print()

print("Test 2: main.py")
print(get_file_content("calculator", "main.py")[:200])
print()

print("Test 3: calculator.py")
print(get_file_content("calculator", "pkg/calculator.py")[:200])
print()

print("Test 4: outside dir")
print(get_file_content("calculator", "/bin/cat"))
print()

print("Test 5: missing file")
print(get_file_content("calculator", "pkg/does_not_exist.py"))
