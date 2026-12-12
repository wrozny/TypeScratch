import os

from Lang.ast_resolution import NameResolver
from Lang.builder import ProjectBuilder
from Lang.parser import Parser
from ScratchCompiler import target, sb3_project, blocks

SCRIPT_PATH = os.path.dirname(os.path.realpath(__file__))
BUILD_FOLDER = os.path.join(SCRIPT_PATH, "build")
TEMP_FOLDER = os.path.join(BUILD_FOLDER, "temp")
OUTPUT_FOLDER = os.path.join(BUILD_FOLDER, "output")

ducky_costume = target.Costume(
    file_path="assets/ducky.png",
    data_format="png",
    name="DuckyIdle",
    px_pivot=(16, 16),
    bitmap_resolution=1
)

empty_background = target.Costume(
    file_path="assets/empty_background.svg",
    data_format="svg",
    name="EMPTY_BACKGROUND",
    px_pivot=(0, 0),
    bitmap_resolution=1
)


def inputs_test() -> sb3_project.Project:
    """
        This returns a project with a sprite containing some command blocks that use Input class for defining parameters
    """
    stage = target.Stage()
    stage.add_costume(empty_background)
    stage.create_variable(var_id="GLOBAL_VAR", default_value="120")

    sprite = target.Sprite(name="Ducky")
    sprite.add_costume(ducky_costume)
    sprite.create_variable(var_id="LOCAL_VAR", default_value=340)

    project_start_definition = blocks.Definitions.WHEN_FLAG_CLICKED
    move_forward_definition = blocks.Definitions.MOVE_STEPS
    goto_definition = blocks.Definitions.GOTO_XY

    start_block = blocks.Block(project_start_definition)

    motion_block = blocks.Block(move_forward_definition)
    motion_block.set_input_value("STEPS", blocks.Input("10"))

    goto_block = blocks.Block(goto_definition)
    goto_block.set_input_value("X", blocks.Input(blocks.VariableReference("LOCAL_VAR")))
    goto_block.set_input_value("Y", blocks.Input("2"))

    block_stack = blocks.BlockStack()
    block_stack.add_block(start_block)
    block_stack.add_block(motion_block)
    block_stack.add_block(goto_block)

    sprite.add_block_stack(block_stack)

    project = sb3_project.Project()
    project.add_sprite(stage)
    project.add_sprite(sprite)

    return project


def fields_test() -> sb3_project.Project:
    """
        This returns a project with a sprite containing some command blocks that have a field to fill in
        fields are for example the window when selecting which variable to change with set variable block
    """
    stage = target.Stage()
    stage.add_costume(empty_background)

    sprite = target.Sprite(name="Ducky")
    sprite.add_costume(ducky_costume)
    sprite.set_property("draggable", True)

    sprite.create_variable("step_size", 15)

    start_block = blocks.Block(blocks.Definitions.WHEN_FLAG_CLICKED)

    step_size_setter = blocks.Block(blocks.Definitions.SET_VARIABLE_TO)
    step_size_setter.set_input_value("VALUE", blocks.Input("30"))
    step_size_setter.set_field_value("VARIABLE",
                                     blocks.FieldInput(blocks.VariableReference("step_size", is_field_selector=True)))

    add_block = blocks.Block(blocks.Definitions.MATH_ADD)
    add_block.set_input_value("NUM1", blocks.Input("10"))
    add_block.set_input_value("NUM2", blocks.Input(blocks.VariableReference("step_size")))

    move_steps_block = blocks.Block(blocks.Definitions.MOVE_STEPS)
    move_steps_block.set_input_value("STEPS", blocks.Input(add_block))

    block_stack = blocks.BlockStack()
    block_stack.add_block(start_block)
    block_stack.add_block(step_size_setter)
    block_stack.add_block(move_steps_block)

    block_stack.add_block(add_block, auto_parent=False)

    sprite.add_block_stack(block_stack)

    project = sb3_project.Project()
    project.add_sprite(stage)
    project.add_sprite(sprite)

    return project


def control_test() -> sb3_project.Project:
    """
        This returns a project with a sprite containing some control blocks like an if
    """
    stage = target.Stage()
    stage.add_costume(empty_background)

    ducky = target.Sprite(name="Ducky")
    ducky.add_costume(ducky_costume)

    main_block_stack = blocks.BlockStack()

    start_block = blocks.Block(blocks.Definitions.WHEN_FLAG_CLICKED)
    main_block_stack.add_block(start_block)

    ducky.create_variable("duck_age", 1)

    age_increment_block = blocks.Block(blocks.Definitions.MATH_ADD)
    age_increment_block.set_input_value("NUM1", blocks.Input(blocks.VariableReference("duck_age")))
    age_increment_block.set_input_value("NUM2", blocks.Input("1"))

    setter_block = blocks.Block(blocks.Definitions.SET_VARIABLE_TO)
    setter_block.set_field_value("VARIABLE",
                                 blocks.FieldInput(blocks.VariableReference("duck_age", is_field_selector=True)))
    setter_block.set_input_value("VALUE", blocks.Input(age_increment_block))

    main_block_stack.add_block(setter_block)
    main_block_stack.add_block(age_increment_block, auto_parent=False)

    block_substack = blocks.BlockStack()

    resize_block = blocks.Block(blocks.Definitions.LOOKS_SET_SIZE_TO)
    resize_block.set_input_value("SIZE", blocks.Input(blocks.VariableReference("duck_age")))

    block_substack.add_block(resize_block)

    age_check = blocks.Block(blocks.Definitions.OPERATOR_GT)
    age_check.set_input_value("OPERAND1", blocks.Input(blocks.VariableReference("duck_age")))
    age_check.set_input_value("OPERAND2", blocks.Input("10"))

    first_if = blocks.Block(blocks.Definitions.CONTROL_IF)
    first_if.set_input_value("CONDITION", blocks.Input(age_check))
    first_if.set_input_value("SUBSTACK", blocks.Input(resize_block))
    main_block_stack.add_block(first_if)
    main_block_stack.add_block(age_check, auto_parent=False)

    project = sb3_project.Project()

    ducky.add_block_stack(block_substack)
    ducky.add_block_stack(main_block_stack)

    project.add_sprite(stage)
    project.add_sprite(ducky)

    return project


def control_test2() -> sb3_project.Project:
    """
        This returns a project with a sprite containing loop control blocks
    """
    stage = target.Stage()
    stage.add_costume(empty_background)

    ducky = target.Sprite()
    ducky.add_costume(ducky_costume)

    # main block stack starts here

    main_block_stack = blocks.BlockStack()

    start_block = blocks.Block(blocks.Definitions.WHEN_FLAG_CLICKED)
    main_block_stack.add_block(start_block)

    repeat_block = blocks.Block(blocks.Definitions.CONTROL_REPEAT)
    repeat_block.set_input_value("TIMES", blocks.Input("100"))
    main_block_stack.add_block(repeat_block)

    forever_block = blocks.Block(blocks.Definitions.CONTROL_FOREVER)
    main_block_stack.add_block(forever_block)

    # repeat substack starts here
    ducky.create_variable("counter", 0)

    repeat_substack = blocks.BlockStack()

    change_variable_by = blocks.Block(blocks.Definitions.CHANGE_VARIABLE_BY)
    change_variable_by.set_input_value("VALUE", blocks.Input("1"))
    change_variable_by.set_field_value("VARIABLE",
                                       blocks.FieldInput(blocks.VariableReference("counter", is_field_selector=True)))
    repeat_substack.add_block(change_variable_by)

    say_block = blocks.Block(blocks.Definitions.SAY)
    say_block.set_input_value("MESSAGE", blocks.Input(blocks.VariableReference("counter")))
    repeat_substack.add_block(say_block)

    repeat_block.set_input_value("SUBSTACK", blocks.Input(repeat_substack.first_block))

    # repeat substack ends here

    # forever substack starts here

    forever_substack = blocks.BlockStack()

    turn_right_block = blocks.Block(blocks.Definitions.TURN_RIGHT)
    turn_right_block.set_input_value("DEGREES", blocks.Input("15"))

    forever_substack.add_block(turn_right_block)

    forever_block.set_input_value("SUBSTACK", blocks.Input(forever_substack.first_block))

    # forever substack ends here

    project = sb3_project.Project()

    ducky.add_block_stack(main_block_stack)
    ducky.add_block_stack(repeat_substack)
    ducky.add_block_stack(forever_substack)

    project.add_sprite(stage)
    project.add_sprite(ducky)

    return project


def procedure_test() -> sb3_project.Project:
    """
        Tests procedure definitions and calls
    """
    stage = target.Stage()
    stage.add_costume(empty_background)

    sprite = target.Sprite()
    sprite.add_costume(ducky_costume)

    sprite.create_variable("sum", 0)

    my_procedure = blocks.Procedure("add", ["a", "b"])

    reference_a = my_procedure.get_parameter_as_input("a")
    reference_b = my_procedure.get_parameter_as_input("b")

    add_operation = blocks.Block(blocks.Definitions.MATH_ADD)
    add_operation.set_input_value("NUM1", reference_a)
    add_operation.set_input_value("NUM2", reference_b)

    set_variable_block = blocks.Block(blocks.Definitions.SET_VARIABLE_TO)
    set_variable_block.set_input_value("VALUE", blocks.Input(add_operation))
    set_variable_block.set_field_value(field_name="VARIABLE", field_value=blocks.FieldInput(
        blocks.VariableReference("sum", is_field_selector=True)))

    block_stack = blocks.BlockStack()

    block_stack.add_block(set_variable_block)
    block_stack.add_block(add_operation, False)

    my_procedure.set_block_stack(block_stack)

    sprite.include_procedure(my_procedure)

    # when flag clicked
    start_block = blocks.Block(blocks.Definitions.WHEN_FLAG_CLICKED)
    procedure_call = my_procedure.generate_call_block([blocks.Input("2"), blocks.Input("4")])

    block_stack = blocks.BlockStack()
    block_stack.add_block(start_block)
    block_stack.add_block(procedure_call)
    sprite.add_block_stack(block_stack)
    # end of when flag clicked

    project = sb3_project.Project()

    project.add_sprite(stage)
    project.add_sprite(sprite)

    return project


def _parse_file(file_path: str):
    if not os.path.exists(file_path):
        return

    parser = Parser()
    parser.feed_file(file_path)
    ast = parser.build_ast()

    print(ast)


def parser_expression_test1():
    _parse_file("LangDemos/expressions.tsl")


def parser_test1():
    parser = Parser()
    file_path = "LangDemos/hello_world.tsl"
    parser.feed_file(file_path)
    print(parser.tokens)


def import_test1():
    _parse_file("LangDemos/imports.tsl")


def ast_resolution_test():
    parser = Parser()
    parser.feed_file("LangDemos/name_resolution.tsl")
    ast = parser.build_ast()
    name_resolver = NameResolver(ast)
    name_resolver.resolve()
    print(ast)
    print(name_resolver.local_variables, name_resolver.global_variables)


def builder_test():
    parser = Parser()
    parser.feed_file("LangDemos/name_resolution.tsl")
    ast = parser.build_ast()
    name_resolver = NameResolver(ast)
    name_resolver.resolve()
    builder = ProjectBuilder(ast)
    builder.generate_local_variables(name_resolver.local_variables)
    builder.generate_global_variables(name_resolver.global_variables)
    builder.compile()
    builder.build()


if __name__ == "__main__":
    builder_test()
