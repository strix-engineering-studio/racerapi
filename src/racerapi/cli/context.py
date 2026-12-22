from dataclasses import dataclass
from enum import StrEnum


class Env(StrEnum):
    dev = "dev"
    test = "test"
    prod = "prod"


class Driver(StrEnum):
    sql = "sql"
    mongo = "mongo"
    auto = "auto"


class ProjectDB(StrEnum):
    sql = "sql"
    mongo = "mongo"
    none = "none"


@dataclass
class CLIContext:
    env: Env = Env.dev
    driver: Driver = Driver.auto
    verbose: bool = False
    dry_run: bool = False
    force: bool = False

    def resolve_driver(self) -> Driver:
        if self.driver != Driver.auto:
            return self.driver
        return Driver.sql
