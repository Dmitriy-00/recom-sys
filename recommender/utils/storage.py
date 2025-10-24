"""In-memory storage for development and testing."""

from typing import Dict, List, Optional
import uuid
from datetime import datetime

from ..models import Material, UserProfile, Program


class InMemoryStorage:
    """
    In-memory storage for materials, users, and programs.

    This is a simple implementation for development and testing.
    In production, this should be replaced with a proper database.
    """

    _instance = None
    _materials: Dict[str, Material] = {}
    _users: Dict[str, UserProfile] = {}
    _programs: Dict[str, Program] = {}

    def __new__(cls):
        """Singleton pattern to ensure shared storage."""
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    # Material operations
    def add_material(self, material: Material) -> Material:
        """Add a new material."""
        if material.id is None:
            material.id = self._generate_id()
        elif material.id in self._materials:
            raise ValueError(f"Material with id {material.id} already exists")

        self._materials[material.id] = material
        return material

    def get_material(self, material_id: str) -> Optional[Material]:
        """Get a material by ID."""
        return self._materials.get(material_id)

    def get_all_materials(self) -> List[Material]:
        """Get all materials."""
        return list(self._materials.values())

    def update_material(self, material: Material) -> Material:
        """Update a material."""
        if material.id not in self._materials:
            raise ValueError(f"Material with id {material.id} not found")

        material.updated_at = datetime.utcnow()
        self._materials[material.id] = material
        return material

    def delete_material(self, material_id: str):
        """Delete a material."""
        if material_id in self._materials:
            del self._materials[material_id]

    # User operations
    def add_user(self, user: UserProfile) -> UserProfile:
        """Add a new user."""
        if user.id is None:
            user.id = self._generate_id()
        elif user.id in self._users:
            raise ValueError(f"User with id {user.id} already exists")

        # Check username uniqueness
        for existing_user in self._users.values():
            if existing_user.username == user.username:
                raise ValueError(f"Username {user.username} already exists")

        self._users[user.id] = user
        return user

    def get_user(self, user_id: str) -> Optional[UserProfile]:
        """Get a user by ID."""
        return self._users.get(user_id)

    def get_user_by_username(self, username: str) -> Optional[UserProfile]:
        """Get a user by username."""
        for user in self._users.values():
            if user.username == username:
                return user
        return None

    def get_all_users(self) -> List[UserProfile]:
        """Get all users."""
        return list(self._users.values())

    def update_user(self, user: UserProfile) -> UserProfile:
        """Update a user."""
        if user.id not in self._users:
            raise ValueError(f"User with id {user.id} not found")

        user.updated_at = datetime.utcnow()
        self._users[user.id] = user
        return user

    def delete_user(self, user_id: str):
        """Delete a user."""
        if user_id in self._users:
            del self._users[user_id]

    # Program operations
    def add_program(self, program: Program) -> Program:
        """Add a new program."""
        if program.id is None:
            program.id = self._generate_id()
        elif program.id in self._programs:
            raise ValueError(f"Program with id {program.id} already exists")

        self._programs[program.id] = program
        return program

    def get_program(self, program_id: str) -> Optional[Program]:
        """Get a program by ID."""
        return self._programs.get(program_id)

    def get_programs_by_user(self, user_id: str) -> List[Program]:
        """Get all programs for a user."""
        return [p for p in self._programs.values() if p.user_id == user_id]

    def get_all_programs(self) -> List[Program]:
        """Get all programs."""
        return list(self._programs.values())

    def update_program(self, program: Program) -> Program:
        """Update a program."""
        if program.id not in self._programs:
            raise ValueError(f"Program with id {program.id} not found")

        program.updated_at = datetime.utcnow()
        self._programs[program.id] = program
        return program

    def delete_program(self, program_id: str):
        """Delete a program."""
        if program_id in self._programs:
            del self._programs[program_id]

    # Helper methods
    @staticmethod
    def _generate_id() -> str:
        """Generate a unique ID."""
        return str(uuid.uuid4())

    def clear_all(self):
        """Clear all data (useful for testing)."""
        self._materials.clear()
        self._users.clear()
        self._programs.clear()

    def get_stats(self) -> Dict[str, int]:
        """Get storage statistics."""
        return {
            "materials": len(self._materials),
            "users": len(self._users),
            "programs": len(self._programs)
        }
