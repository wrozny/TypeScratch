from dataclasses import fields

from .scratch_ast import *
from .smart_iterator import SmartIterator


@dataclass
class ScopeValue:
    """
    Defines a scope value
    each value contains its referred to name like variable "i" or function "sum"
    and it's real identifier which is unique in each scope so multiple variables with same name can exist in different scopes
    after name resolution a number is connected to the beggining of string to form the unique identifier so next "i" variables
    wil' be internally identified as: "1-i", "2-i", "3-i", "4-i", "5-i", etc.
    """
    name: str
    identifier: str


@dataclass
class VariableScopeValue(ScopeValue):
    """
    Scope value which defines variable
    """
    pass


@dataclass
class ParameterScopeValue(ScopeValue):
    """
    Scope value which defines parameters
    """
    pass


class ASTResolutionException(Exception):
    """
    Exception that occurs when any of ast resolution fails
    """
    pass


def raise_ast_resolution_exception(node: ASTNode, message: str):
    """
    Raises an ASTResolutionException at specific node with specified message
    :param node: Node where exception occurs
    :param message: Message to be displayed inside the exception
    """
    location = f"line: {node.line}, column: {node.column}"
    # if self.current_file:
    #     location = f"file: {self.current_file}, {location}"
    raise ASTResolutionException(f"{message}, {location}")


class NameResolver:
    def __init__(self, ast: list[ASTNode]):
        self.ast = ast
        self._unique_prefix_counter = 0

        self._current_sprite: str | None = None
        self.global_variables: set[str] = set()
        self.local_variables: dict[str, set[str]] = {}

    def _get_unique_prefix(self) -> int:
        """
        Creates new unique integer for name resolution prefix
        :return: Unique integer value for name resolution
        """
        self._unique_prefix_counter += 1
        return self._unique_prefix_counter

    def get_unique_prefixed_name(self, name: str) -> str:
        """
        Adds a unique prefix to a name so no collisions occur
        :param name: name to add the prefix to
        :return: resolved name
        """
        prefix = self._get_unique_prefix()
        return f"{prefix}-{name}"

    def create_global_variable(self, variable_identifier):
        """
        Adds a variable identifier to global variables list
        :param variable_identifier: the variable identifier
        """
        self.global_variables.add(variable_identifier)

    def create_local_variable(self, sprite_name: str, variable_identifier: str):
        """
        Adds a variable identifier to the local variables
        :param sprite_name: sprite to add the variable to
        :param variable_identifier: the variable identifier
        """
        if sprite_name not in self.local_variables:
            self.local_variables[sprite_name] = set()
        self.local_variables[sprite_name].add(variable_identifier)

    def _resolve_nodes(self, nodes: list[ASTNode], scope: dict[str, ScopeValue]):
        """
        Recursively resolves VariableReference variable identifier property based on the scope.
        Resolves converting VariableReference into ParameterReference if name matches parameter
        :param nodes: list of nodes (ast)
        :param scope: map of existing variables
        """
        for node_controller, node in SmartIterator(nodes):
            if isinstance(node, VariableDeclaration):
                scope[node.variable_name] = VariableScopeValue(
                    name=node.variable_name,
                    identifier=self.get_unique_prefixed_name(node.variable_name)
                )

                variable_identifier = scope[node.variable_name].identifier

                if self._current_sprite:
                    self.create_local_variable(self._current_sprite, variable_identifier)
                else:
                    self.create_global_variable(variable_identifier)

                node_controller.dispose()
                continue

            if isinstance(node, VariableReference):
                scope_value = scope.get(node.variable_name, None)

                if scope_value is None:
                    raise_ast_resolution_exception(node,
                                                   f"Failed to index '{node.variable_name}' as any type of value! ")

                if isinstance(scope_value, ParameterScopeValue):
                    node_controller.replace(
                        ParameterReference(
                            line=node.line,
                            column=node.column,
                            parameter_name=scope_value.name,
                            parameter_identifier=scope_value.identifier
                        )
                    )
                    continue

                if isinstance(scope_value, VariableScopeValue):
                    node.variable_identifier = scope_value.identifier
                    continue

            if isinstance(node, VariableSet):
                variable_scope_value = scope.get(node.variable_name, None)
                if variable_scope_value is None:
                    raise_ast_resolution_exception(node, f"Failed to find a variable with name '{node.variable_name}'")

                if not isinstance(variable_scope_value, VariableScopeValue):
                    raise_ast_resolution_exception(node,
                                                   f"Identifier '{node.variable_name}' is not a variable! Got {type(variable_scope_value)}")

                node.variable_identifier = variable_scope_value.identifier
                continue

            if isinstance(node, ProcedureDefinition):
                passed_scope = scope.copy()

                for parameter in node.parameters:
                    passed_scope[parameter] = ParameterScopeValue(
                        name=parameter,
                        identifier=self.get_unique_prefixed_name(parameter)
                    )

                self._resolve_nodes(node.body, passed_scope)
                continue

            if isinstance(node, SpriteDefinition):
                passed_scope = scope.copy()
                self._current_sprite = node.name
                self._resolve_nodes(node.body, passed_scope)
                self._current_sprite = None
                continue

            for node_field in fields(node):
                field_value = getattr(node, node_field.name)
                copy_scope = node_field.metadata.get("copy_scope", None)

                passed_scope = scope.copy() if copy_scope else scope

                if isinstance(field_value, ASTNode):
                    self._resolve_nodes([field_value], passed_scope)

                if isinstance(field_value, list) and copy_scope is not None and len(field_value) > 0:
                    self._resolve_nodes(field_value, passed_scope)

    def resolve(self):
        """
        Resolves variable names as well as parameters inside function/procedure body
        Each variable declaration maps variable name to a unique variable identifier so no collisions occur.
        Changes VariableReference to ParameterReference if name corresponds to a parameter rather than a variable
        """
        self._resolve_nodes(self.ast, {})
