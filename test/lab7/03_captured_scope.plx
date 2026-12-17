var name = "global";
{
    fun show() { print name; }
    show();
    var name = "local";
    show();
}
