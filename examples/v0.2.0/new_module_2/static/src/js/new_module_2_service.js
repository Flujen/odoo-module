import {registry} from "@web/core/registry";

// Example service: use it with useService("new_module_2.greeting")
registry.category("services").add("new_module_2.greeting", {
    start() {
        return {greet: (name) => `Hello, ${name}`};
    },
});
