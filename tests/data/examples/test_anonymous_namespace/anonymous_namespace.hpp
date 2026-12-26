#pragma once

/** Only visible in this file. */
namespace {

/** A variable in an anonymous namespace. */
int hidden_value;

/** A class in an anonymous namespace. */
class Hidden {
public:
    /** A method of a class in an anonymous namespace. */
    void method();
};

}  // namespace

/** A named namespace. */
namespace outer {

/** An anonymous namespace in a named one. */
namespace {

/** A function in a nested anonymous namespace. */
void nested_function(int a);

}  // namespace

}  // namespace outer
