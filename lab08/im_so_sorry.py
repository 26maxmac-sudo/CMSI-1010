def print_count_down(n):
    for count in range(n, 0, -1):
        print(count)
    print("BOOM")



print_count_down(10)


def print_count_up(n):
    if n <= 11:
        print("BOOM")
    else:
        print(n)
        print_count_up(n + 1)

print_count_up(0)


def sum_of_digits(n):
    """Return the sum of the digits of the positive integer n."""
    if n < 10:
        return n
    return n % 10 + sum_of_digits(n // 10)


def factorial(n):
    """Return the factorial of the positive integer n."""
    if n <= 1:
        return 1
    return n * factorial(n - 1)


print(sum_of_digits(1234))
print(factorial(5))
