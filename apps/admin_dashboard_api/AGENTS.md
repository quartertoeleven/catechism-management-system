# Programing Guidelines

- Each endpoint should have it's own implementation (query / command and their handlers) in application layer.
- The controller only use `mediator` to "send the request" to their corresponding query / command handlers.
- The file structure of query/commands should look like the following

```
.
└── application/
    └── src/
        └── application/
            └── module_one/
                ├── queries/
                │   ├── first_query/
                │   │   ├── name_of_first_query.cs
                │   │   └── name_of_first_query_handler.cs
                │   └── second_query/
                │       ├── name_of_second_query.cs
                │       └── name_of_second_query_handlers.cs
                └── commands/
                    └── first_command/
                        ├── name_of_first_command.cs
                        └── name_of_first_command_handler.cs
```