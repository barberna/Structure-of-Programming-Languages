var x = 1;
{ x = 2; }
print x;
{
  var x;
  print x == nil;
  x = 3;
  print x;
}
print x;
