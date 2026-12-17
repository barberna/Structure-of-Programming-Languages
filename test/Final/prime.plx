fun primeNumber(num) {
    if (num <= 0) return "error: expected a positive integer";

    var wholeCheck = num;

    while (wholeCheck >= 1) {
        wholeCheck = wholeCheck - 1;
    }

    if (wholeCheck != 0) return "error: expected a whole integer";

    if (num == 1) return false;

    var i = 2;

    while (i * i <= num) {
        var remainder = num;
        while(remainder > 0) {
            remainder = remainder - i;
        }

        if (remainder == 0) {
            return false;
        }
        i = i + 1;
    }

    return true;
}

print "Is 2 prime?";
print "Expected: true";
print primeNumber(2);
print "";

print "Is 1021 prime?";
print "Expected: true";
print primeNumber(1021);
print "";

print "Is 1023 prime?";
print "Expected: false";
print primeNumber(1023);
print "";

print "Is 9 prime?";
print "Expected: false";
print primeNumber(9);
print "";

print "Is 3.14 prime?";
print "Expected: error";
print primeNumber(3.14);
print "";

print "Is 0 prime?";
print "Expected: error";
print primeNumber(0);
print "";

print "Is -3 prime?";
print "Expected: error";
print primeNumber(-3);
print "";

print "Is '42' prime?";
print "Expected: error";
print primeNumber("42");


