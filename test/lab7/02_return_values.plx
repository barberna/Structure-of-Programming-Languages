fun early() {
    if (true) { return 7; }
    print "unreachable";
}
fun bare() {
    return;
    print "unreachable";
}
fun fallThrough() {}
print early();
print bare();
print fallThrough();
