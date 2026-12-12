import os

from Lang.scratch_ast import ASTNode
from ScratchCompiler import target, blocks, sb3_project, asset_provider


class ProjectBuilder:
    def __init__(self, ast: list[ASTNode]):
        self.ast = ast
        self.project = sb3_project.Project()
        self.stage = sb3_project.Stage()
        self.sprites: dict[str, sb3_project.Sprite] = {}

    def ensure_sprite_exists(self, sprite_name: str) -> sb3_project.Sprite:
        """
        If sprite exists returns it, otherwise creates a new one and returns it.
        :param sprite_name: Name of the sprite to create
        :return: current or newly created sprite
        """
        if sprite_name in self.sprites:
            return self.sprites[sprite_name]
        self.sprites[sprite_name] = sb3_project.Sprite(name=sprite_name)
        return self.sprites[sprite_name]

    def generate_local_variables(self, local_variables: dict[str, set[str]]):
        """
        For each key representing sprite name, adds variables with given variable identifiers defined in a set
        :param local_variables: list of sprites and variables to create
        """
        for target_sprite in local_variables:
            variable_identifiers = local_variables[target_sprite]
            sprite = self.ensure_sprite_exists(target_sprite)

            for variable_identifier in variable_identifiers:
                sprite.create_variable(
                    var_id=variable_identifier,
                    default_value=""
                )

    def generate_global_variables(self, global_variables: set[str]):
        """
        Creates global variables defined in a set of variable identifiers
        :param global_variables: set of variable identifiers to create
        """
        for variable_identifier in global_variables:
            self.stage.create_variable(
                var_id=variable_identifier,
                default_value=""
            )

    def _compile_branch(self, branch: list[ASTNode]):
        pass

    def compile(self):
        """
        Compiles the AST using ScratchCompiler
        """
        self._compile_branch(self.ast)
        self.stage.add_costume(asset_provider.get_background_costume())
        self.project.add_sprite(self.stage)
        for sprite in self.sprites.values():
            sprite.add_costume(asset_provider.get_sprite_costume())
            self.project.add_sprite(sprite)

    def build(self, project_name: str = "Project", temp_folder_path: str = "build/temp",
              output_folder_path: str = "build/output"):
        """
        Builds the project to target directory
        :param project_name:
        :param temp_folder_path:
        :param output_folder_path:
        :return:
        """
        sb3_project.build_sb3_from_project(
            project=self.project,
            project_name=project_name,
            temp_folder_path=temp_folder_path,
            output_folder_path=output_folder_path,
        )
