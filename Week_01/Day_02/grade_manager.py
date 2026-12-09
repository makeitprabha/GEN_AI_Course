
# Function to calculate grade
def calculate_grade(marks):
    if marks >= 90:
        return "A"
    elif marks >= 80:
        return "B"
    elif marks >= 70:
        return "C"
    elif marks >= 60:
        return "D"
    else:
        return "F"


# Function to get student count
def get_student_count():
    while True:
        try:
            count = int(input("How many students do you want to enter? "))

            if count <= 0:
                raise ValueError("Student count must be greater than 0.")

            return count

        except Exception as e:
            print("Error:", e)


# Function to get student details
def get_student_details():
    while True:
        try:
            name = input("Enter student's name: ").strip()

            if not name:
                raise ValueError("Student name cannot be empty.")

            marks = float(input("Enter marks (0-100): "))

            if not 0 <= marks <= 100:
                raise ValueError("Marks must be between 0 and 100.")

            grade = calculate_grade(marks)

            return {
                "name": name,
                "marks": marks,
                "grade": grade
            }

        except Exception as e:
            print("Error:", e)
            print("Please enter student details again.")


# Function to calculate statistics
def calculate_statistics(students):
    try:
        marks = [student["marks"] for student in students]

        average = sum(marks) / len(marks)
        highest = max(marks)
        lowest = min(marks)

        print("-" * 45)
        print(f"Average Marks : {average:.2f}")
        print(f"Highest Marks : {highest:.2f}")
        print(f"Lowest Marks  : {lowest:.2f}")
        print("-" * 45)

    except Exception as e:
        print("Error calculating statistics:", e)


# Function to display students
def display_students(students):
    print("\n----- Student Grade Report -----")

    print(f"{'Name':<20}{'Marks':<15}{'Grade':<10}")
    print("-" * 45)

    for student in students:
        print(f"{student['name']:<20}"
              f"{student['marks']:<15}"
              f"{student['grade']:<10}")

    calculate_statistics(students)


# Main function
def main():
    students = []

    count = get_student_count()

    for i in range(count):
        print(f"\nEnter details for student {i + 1}")

        student = get_student_details()
        students.append(student)

    display_students(students)


# Program execution
if __name__ == "__main__":
    main()
