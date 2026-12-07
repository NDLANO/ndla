export type paths = {
    "/myndla-api/v1/users": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        /**
         * Get user data
         * @description Get user data
         */
        get: operations["getMyndla-apiV1Users"];
        /**
         * Create or update the user
         * @description Creates or updates the current user with data from Feide
         */
        put: operations["putMyndla-apiV1Users"];
        post?: never;
        delete?: never;
        options?: never;
        head?: never;
        /**
         * Update user data
         * @description Update user data
         */
        patch: operations["patchMyndla-apiV1Users"];
        trace?: never;
    };
    "/myndla-api/v1/users/delete-personal-data": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        get?: never;
        put?: never;
        post?: never;
        /**
         * Delete all data connected to this user
         * @description Delete all data connected to this user
         */
        delete: operations["deleteMyndla-apiV1UsersDelete-personal-data"];
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/myndla-api/v1/users/export": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        /**
         * Export all stored user-related data as a json structure
         * @description Export all stored user-related data as a json structure
         */
        get: operations["getMyndla-apiV1UsersExport"];
        put?: never;
        post?: never;
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/myndla-api/v1/users/import": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        get?: never;
        put?: never;
        /**
         * Import all stored user-related data from a exported json structure
         * @description Import all stored user-related data from a exported json structure
         */
        post: operations["postMyndla-apiV1UsersImport"];
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/myndla-api/v1/stats": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        /**
         * Get stats
         * @description Get stats
         */
        get: operations["getMyndla-apiV1Stats"];
        put?: never;
        post?: never;
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/myndla-api/v1/stats/favorites": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        /**
         * Get number of favorites for favorited resources
         * @description Get number of favorites for favorited resources
         */
        get: operations["getMyndla-apiV1StatsFavorites"];
        put?: never;
        post?: never;
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/myndla-api/v1/stats/favorites/{resourceType}/{resourceIds}": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        /**
         * Get folder resource favorites
         * @description Get folder resource favorites
         */
        get: operations["getMyndla-apiV1StatsFavoritesResourcetypeResourceids"];
        put?: never;
        post?: never;
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/myndla-api/v1/config/{config-key}": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        /**
         * Get db configuration by key
         * @description Get db configuration by key
         */
        get: operations["getMyndla-apiV1ConfigConfig-key"];
        put?: never;
        /**
         * Update configuration used by api.
         * @description Update configuration used by api.
         */
        post: operations["postMyndla-apiV1ConfigConfig-key"];
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/myndla-api/v1/folders": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        /**
         * Fetch top folders that belongs to a user
         * @description Fetch top folders that belongs to a user
         */
        get: operations["getMyndla-apiV1Folders"];
        put?: never;
        /**
         * Creates new folder
         * @description Creates new folder
         */
        post: operations["postMyndla-apiV1Folders"];
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/myndla-api/v1/folders/resources": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        /**
         * Fetch all resources that belongs to a user
         * @description Fetch all resources that belongs to a user
         */
        get: operations["getMyndla-apiV1FoldersResources"];
        put?: never;
        post?: never;
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/myndla-api/v1/folders/resources/recent": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        /**
         * Fetch the most recent favorited resource across all users
         * @description Fetch the most recent favorited resource across all users
         */
        get: operations["getMyndla-apiV1FoldersResourcesRecent"];
        put?: never;
        post?: never;
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/myndla-api/v1/folders/{folder-id}": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        /**
         * Fetch a folder and all its content
         * @description Fetch a folder and all its content
         */
        get: operations["getMyndla-apiV1FoldersFolder-id"];
        put?: never;
        post?: never;
        /**
         * Remove folder from user folders
         * @description Remove folder from user folders
         */
        delete: operations["deleteMyndla-apiV1FoldersFolder-id"];
        options?: never;
        head?: never;
        /**
         * Update folder with new data
         * @description Update folder with new data
         */
        patch: operations["patchMyndla-apiV1FoldersFolder-id"];
        trace?: never;
    };
    "/myndla-api/v1/folders/resources/connections": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        /**
         * Fetch resource connections by resource path
         * @description Fetch resource connections by resource path
         */
        get: operations["getMyndla-apiV1FoldersResourcesConnections"];
        put?: never;
        post?: never;
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/myndla-api/v1/folders/resources/path": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        /**
         * Fetch resource by path
         * @description Fetch resource by path
         */
        get: operations["getMyndla-apiV1FoldersResourcesPath"];
        put?: never;
        post?: never;
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/myndla-api/v1/folders/resources/tags": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        /**
         * Fetch all tags that belongs to a user
         * @description Fetch all tags that belongs to a user
         */
        get: operations["getMyndla-apiV1FoldersResourcesTags"];
        put?: never;
        post?: never;
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/myndla-api/v1/folders/resources/has-favorited": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        /**
         * Check if a resource has been favorited by the user
         * @description Check if a resource has been favorited by the user
         */
        get: operations["getMyndla-apiV1FoldersResourcesHas-favorited"];
        put?: never;
        post?: never;
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/myndla-api/v1/folders/{folder-id}/resources": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        get?: never;
        put?: never;
        /**
         * Creates new folder resource
         * @description Creates new folder resource
         */
        post: operations["postMyndla-apiV1FoldersFolder-idResources"];
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/myndla-api/v1/folders/resources/root": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        /**
         * Fetch root resources
         * @description Fetch root resources
         */
        get: operations["getMyndla-apiV1FoldersResourcesRoot"];
        put?: never;
        /**
         * Creates a resource at root level
         * @description Creates a resource at root level
         */
        post: operations["postMyndla-apiV1FoldersResourcesRoot"];
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/myndla-api/v1/folders/resources/{resource-id}": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        get?: never;
        put?: never;
        post?: never;
        delete?: never;
        options?: never;
        head?: never;
        /**
         * Updated selected resource
         * @description Updates selected resource
         */
        patch: operations["patchMyndla-apiV1FoldersResourcesResource-id"];
        trace?: never;
    };
    "/myndla-api/v1/folders/{folder-id}/resources/batch": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        get?: never;
        put?: never;
        post?: never;
        /**
         * Delete a set of resources from a folder
         * @description Delete a set of resources from a folder
         */
        delete: operations["deleteMyndla-apiV1FoldersFolder-idResourcesBatch"];
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/myndla-api/v1/folders/{folder-id}/resources/{resource-id}": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        get?: never;
        put?: never;
        post?: never;
        /**
         * Delete selected resource
         * @description Delete selected resource
         */
        delete: operations["deleteMyndla-apiV1FoldersFolder-idResourcesResource-id"];
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/myndla-api/v1/folders/resources/root/batch": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        get?: never;
        put?: never;
        post?: never;
        /**
         * Delete a set of root resources
         * @description Delete a set of root resources
         */
        delete: operations["deleteMyndla-apiV1FoldersResourcesRootBatch"];
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/myndla-api/v1/folders/resources/root/{resource-id}": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        get?: never;
        put?: never;
        post?: never;
        /**
         * Delete selected root resource
         * @description Delete selected root resource
         */
        delete: operations["deleteMyndla-apiV1FoldersResourcesRootResource-id"];
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/myndla-api/v1/folders/shared/{folder-id}": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        /**
         * Fetch a shared folder and all its content
         * @description Fetch a shared folder and all its content
         */
        get: operations["getMyndla-apiV1FoldersSharedFolder-id"];
        put?: never;
        post?: never;
        delete?: never;
        options?: never;
        head?: never;
        /**
         * Change status for given folder and all its subfolders
         * @description Change status for given folder and all its subfolders
         */
        patch: operations["patchMyndla-apiV1FoldersSharedFolder-id"];
        trace?: never;
    };
    "/myndla-api/v1/folders/clone/{source-folder-id}": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        get?: never;
        put?: never;
        /**
         * Creates new folder structure based on source folder structure
         * @description Creates new folder structure based on source folder structure
         */
        post: operations["postMyndla-apiV1FoldersCloneSource-folder-id"];
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/myndla-api/v1/folders/sort-resources/root": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        get?: never;
        /**
         * Decide order of root resource ids
         * @description Decide order of root resource ids
         */
        put: operations["putMyndla-apiV1FoldersSort-resourcesRoot"];
        post?: never;
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/myndla-api/v1/folders/sort-resources/{folder-id}": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        get?: never;
        /**
         * Decide order of resource ids in a folder
         * @description Decide order of resource ids in a folder
         */
        put: operations["putMyndla-apiV1FoldersSort-resourcesFolder-id"];
        post?: never;
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/myndla-api/v1/folders/sort-subfolders": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        get?: never;
        /**
         * Decide order of subfolder ids in a folder
         * @description Decide order of subfolder ids in a folder
         */
        put: operations["putMyndla-apiV1FoldersSort-subfolders"];
        post?: never;
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/myndla-api/v1/folders/sort-saved": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        get?: never;
        /**
         * Decide order of saved shared folders
         * @description Decide order of saved shared folders
         */
        put: operations["putMyndla-apiV1FoldersSort-saved"];
        post?: never;
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/myndla-api/v1/folders/shared/{folder-id}/save": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        get?: never;
        put?: never;
        /**
         * Saves a shared folder
         * @description Saves a shared folder
         */
        post: operations["postMyndla-apiV1FoldersSharedFolder-idSave"];
        /**
         * Deletes a saved shared folder
         * @description Deletes a saved shared folder
         */
        delete: operations["deleteMyndla-apiV1FoldersSharedFolder-idSave"];
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/myndla-api/v1/folders/resources/move": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        get?: never;
        /**
         * Move a resource from one folder to another
         * @description Move a resource from one folder to another
         */
        put: operations["putMyndla-apiV1FoldersResourcesMove"];
        post?: never;
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/myndla-api/v1/folders/resources/move/batch": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        get?: never;
        /**
         * Move several resources from one folder to another
         * @description Move several resources from one folder to another
         */
        put: operations["putMyndla-apiV1FoldersResourcesMoveBatch"];
        post?: never;
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/myndla-api/v1/folders/resources/copy/batch": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        get?: never;
        /**
         * Copy several resources from one folder to another
         * @description Copy several resources from one folder to another
         */
        put: operations["putMyndla-apiV1FoldersResourcesCopyBatch"];
        post?: never;
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/myndla-api/v1/robots": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        /**
         * List out all of your own robot definitions
         * @description List out all of your own robot definitions
         */
        get: operations["getMyndla-apiV1Robots"];
        put?: never;
        /**
         * Create a new robot definition
         * @description Create a new robot definition
         */
        post: operations["postMyndla-apiV1Robots"];
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/myndla-api/v1/robots/{robot-id}": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        /**
         * Get single robot definition
         * @description Get single robot definition
         */
        get: operations["getMyndla-apiV1RobotsRobot-id"];
        put?: never;
        post?: never;
        /**
         * Delete a robot definition
         * @description Delete a robot definition
         */
        delete: operations["deleteMyndla-apiV1RobotsRobot-id"];
        options?: never;
        head?: never;
        /**
         * Update a robot definition
         * @description Update a robot definition
         */
        patch: operations["patchMyndla-apiV1RobotsRobot-id"];
        trace?: never;
    };
    "/myndla-api/v1/robots/{robot-id}/{robot-status}": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        get?: never;
        /**
         * Update a robot definition status
         * @description Update a robot definition status
         */
        put: operations["putMyndla-apiV1RobotsRobot-idRobot-status"];
        post?: never;
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/myndla-api/v1/quiz": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        /**
         * List the quizzes owned by the authenticated user
         * @description List the quizzes owned by the authenticated user
         */
        get: operations["getMyndla-apiV1Quiz"];
        put?: never;
        /**
         * Create a new quiz
         * @description Create a new quiz owned by the authenticated user
         */
        post: operations["postMyndla-apiV1Quiz"];
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/myndla-api/v1/quiz/saved": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        /**
         * List quizzes the authenticated user has saved
         * @description List quizzes the authenticated user has saved
         */
        get: operations["getMyndla-apiV1QuizSaved"];
        put?: never;
        post?: never;
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/myndla-api/v1/quiz/{quiz-id}": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        /**
         * Fetch a quiz by id
         * @description Fetch a quiz. Correct answers are only included for the owner or NDLA employees.
         */
        get: operations["getMyndla-apiV1QuizQuiz-id"];
        /**
         * Update an existing quiz
         * @description Update an existing quiz owned by the authenticated user
         */
        put: operations["putMyndla-apiV1QuizQuiz-id"];
        post?: never;
        /**
         * Delete a quiz
         * @description Delete a quiz owned by the authenticated user
         */
        delete: operations["deleteMyndla-apiV1QuizQuiz-id"];
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/myndla-api/v1/quiz/{quiz-id}/status/{status}": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        get?: never;
        /**
         * Update quiz status
         * @description Toggle a quiz owned by the authenticated user between PRIVATE and PUBLIC
         */
        put: operations["putMyndla-apiV1QuizQuiz-idStatusStatus"];
        post?: never;
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/myndla-api/v1/quiz/{quiz-id}/clone": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        get?: never;
        put?: never;
        /**
         * Clone an existing quiz
         * @description Clone an existing quiz
         */
        post: operations["postMyndla-apiV1QuizQuiz-idClone"];
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/myndla-api/v1/quiz/{quiz-id}/save": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        get?: never;
        put?: never;
        /**
         * Save a quiz
         * @description Save a viewable quiz to the authenticated user's saved quizzes
         */
        post: operations["postMyndla-apiV1QuizQuiz-idSave"];
        /**
         * Remove a saved quiz
         * @description Remove a quiz from the authenticated user's saved quizzes
         */
        delete: operations["deleteMyndla-apiV1QuizQuiz-idSave"];
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/myndla-api/v1/quiz/{quiz-id}/questions": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        get?: never;
        put?: never;
        /**
         * Add a question to a quiz
         * @description Add a question to a quiz owned by the authenticated user
         */
        post: operations["postMyndla-apiV1QuizQuiz-idQuestions"];
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/myndla-api/v1/quiz/{quiz-id}/questions/{question-id}": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        get?: never;
        /**
         * Update a question
         * @description Update a question in a quiz owned by the authenticated user
         */
        put: operations["putMyndla-apiV1QuizQuiz-idQuestionsQuestion-id"];
        post?: never;
        /**
         * Delete a question from a quiz
         * @description Delete a question from a quiz owned by the authenticated user
         */
        delete: operations["deleteMyndla-apiV1QuizQuiz-idQuestionsQuestion-id"];
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/myndla-api/v1/quiz/{quiz-id}/check-answer": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        get?: never;
        put?: never;
        /**
         * Check a single question answer
         * @description Evaluates a single answer against the correct solution. Works on public quizzes, or private quizzes belonging to the caller.
         */
        post: operations["postMyndla-apiV1QuizQuiz-idCheck-answer"];
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/myndla-api/v1/quiz/{quiz-id}/check-quiz": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        get?: never;
        put?: never;
        /**
         * Check all answers for a quiz
         * @description Evaluates a full set of answers. Works on public quizzes, or private quizzes belonging to the caller.
         */
        post: operations["postMyndla-apiV1QuizQuiz-idCheck-quiz"];
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
};
export type webhooks = Record<string, never>;
export type components = {
    schemas: {
        /** AllErrors */
        AllErrors: components["schemas"]["ErrorBody"] | components["schemas"]["NotFoundWithSupportedLanguages"] | components["schemas"]["ValidationErrorBody"];
        /**
         * AlternativeDTO
         * @description A single answer alternative for SINGLE_CHOICE or MULTI_CHOICE questions
         */
        AlternativeDTO: {
            /**
             * Format: uuid
             * @description Unique identifier for the alternative
             */
            id: string;
            /** @description Answer text */
            text: string;
            /** @description Whether this alternative is correct (visible to the owner only) */
            isCorrect?: boolean;
        };
        /**
         * AuthorDTO
         * @description Information about an author
         */
        AuthorDTO: {
            type: components["schemas"]["ContributorType"];
            /** @description The name of the of the author */
            name: string;
        };
        /** BreadcrumbDTO */
        BreadcrumbDTO: {
            /**
             * Format: uuid
             * @description UUID of the folder
             */
            id: string;
            /** @description Folder name */
            name: string;
        };
        /**
         * CheckQuizDTO
         * @description Input for checking all answers in a quiz
         */
        CheckQuizDTO: {
            /** @description Answers for each question */
            answers: components["schemas"]["QuestionAnswerDTO"][];
        };
        /**
         * CommentDTO
         * @description Information about a comment attached to an article
         */
        CommentDTO: {
            /** @description Id of the comment */
            id: string;
            /** @description Content of the comment */
            content: string;
            /** @description When the comment was created */
            created: string;
            /** @description When the comment was last updated */
            updated: string;
            /** @description If the comment is open or closed */
            isOpen: boolean;
            /** @description If the comment is solved or not */
            solved: boolean;
        };
        /**
         * ConfigKey
         * @enum {string}
         */
        ConfigKey: "MY_NDLA_WRITE_RESTRICTED";
        /**
         * ConfigMetaDTO
         * @description Describes configuration value.
         */
        ConfigMetaDTO: {
            /** @description Configuration key */
            key: string;
            /** @description Configuration value. */
            value: string[] | boolean;
            /** @description Date of when configuration was last updated */
            updatedAt: string;
            /** @description UserId of who last updated the configuration parameter. */
            updatedBy: string;
        };
        /**
         * ConfigMetaRestrictedDTO
         * @description Describes configuration value.
         */
        ConfigMetaRestrictedDTO: {
            /** @description Configuration key */
            key: string;
            /** @description Configuration value. */
            value: string[] | boolean;
        };
        /** ConfigMetaValueDTO */
        ConfigMetaValueDTO: {
            /** @description Value to set configuration param to. */
            value: string[] | boolean;
        };
        /**
         * ContributorType
         * @description The description of the author. Eg. Photographer or Supplier
         * @enum {string}
         */
        ContributorType: "artist" | "cowriter" | "compiler" | "composer" | "correction" | "director" | "distributor" | "editorial" | "facilitator" | "idea" | "illustrator" | "linguistic" | "originator" | "photographer" | "processor" | "publisher" | "reader" | "rightsholder" | "scriptwriter" | "supplier" | "translator" | "writer";
        /** CopyResourcesDTO */
        CopyResourcesDTO: {
            /**
             * Format: uuid
             * @description Folder to move to. Empty value moves resource to root.
             */
            toFolderId: string | null;
            /** @description The resources to move */
            resourceIds: string[];
        };
        /** CopyrightDTO */
        CopyrightDTO: {
            /** @description Describes the license of the learningpath */
            license: components["schemas"]["LicenseDTO"];
            /** @description List of authors */
            contributors: components["schemas"]["AuthorDTO"][];
        };
        /**
         * CoverPhotoDTO
         * @description Information about where the cover photo can be found
         */
        CoverPhotoDTO: {
            url: string;
            metaUrl: string;
        };
        /**
         * CreateRobotDefinitionDTO
         * @description DTO for creating a new robot definition
         */
        CreateRobotDefinitionDTO: {
            status?: components["schemas"]["RobotStatus"];
            /** @description DTO for robot configuration */
            configuration: components["schemas"]["RobotConfigurationDTO"];
        };
        /** DescriptionDTO */
        DescriptionDTO: {
            /** @description The learningpath description. Basic HTML allowed */
            description: string;
            /** @description ISO 639-1 code that represents the language used in description */
            language: string;
        };
        /**
         * DisplaySettings
         * @description Display settings
         */
        DisplaySettings: {
            randomOrder: boolean;
            randomSubset: boolean;
            /** Format: int32 */
            questionCount?: number;
            alternativesRandomOrder: boolean;
        };
        /**
         * EmbedUrlV2DTO
         * @description The embed content for the learningstep
         */
        EmbedUrlV2DTO: {
            /** @description The url */
            url: string;
            /** @description Type of embed content */
            embedType: string;
        };
        /**
         * ErrorBody
         * @description Information about an error
         */
        ErrorBody: {
            /** @description Code stating the type of error */
            code: string;
            /** @description Description of the error */
            description: string;
            /** @description When the error occurred */
            occurredAt: string;
            /**
             * Format: int32
             * @description Numeric http status code
             */
            statusCode: number;
        };
        /** ExportedUserDataDTO */
        ExportedUserDataDTO: {
            /** @description The users data */
            userData: components["schemas"]["MyNDLAUserDTO"];
            /** @description The users folders */
            folders: components["schemas"]["FolderDTO"][];
            /** @description Resources saved on the root level */
            rootResources: components["schemas"]["ResourceDTO"][];
            /** @description The users learningpaths. Only included when exporting with `include-learningpaths` */
            learningpaths?: components["schemas"]["LearningPathV2DTO"][];
        };
        /** FeideAccessTokenDTO */
        FeideAccessTokenDTO: {
            accessToken: string;
        };
        /** FolderDTO */
        FolderDTO: {
            /**
             * Format: uuid
             * @description UUID of the folder
             */
            id: string;
            /** @description Folder name */
            name: string;
            /** @description Folder status */
            status: string;
            /**
             * Format: uuid
             * @description UUID of parent folder
             */
            parentId?: string;
            /** @description List of parent folders to resource */
            breadcrumbs: components["schemas"]["BreadcrumbDTO"][];
            /** @description List of subfolders */
            subfolders: components["schemas"]["FolderDataDTO"][];
            /** @description List of resources */
            resources: components["schemas"]["ResourceDTO"][];
            /**
             * Format: int32
             * @description Where the folder is sorted within its parent
             */
            rank: number;
            /** @description When the folder was created */
            created: string;
            /** @description When the folder was updated */
            updated: string;
            /** @description When the folder was last shared */
            shared?: string;
            /** @description Description of the folder */
            description?: string;
            /** @description Owner of the folder, if the owner have opted in to share their name */
            owner?: components["schemas"]["OwnerDTO"];
        };
        /** FolderDataDTO */
        FolderDataDTO: components["schemas"]["FolderDTO"];
        /** FolderSortRequestDTO */
        FolderSortRequestDTO: {
            /** @description List of the children ids in sorted order, MUST be all ids */
            sortedIds: string[];
        };
        /**
         * FolderStatus
         * @enum {string}
         */
        FolderStatus: "private" | "shared";
        /**
         * GlossaryPairDTO
         * @description A glossary pair used in MATCHING questions
         */
        GlossaryPairDTO: {
            /** @description Word or term */
            word: string;
            /** @description Definition or translation */
            definition: string;
        };
        /** IntroductionDTO */
        IntroductionDTO: {
            /** @description The introduction to the learningpath. Basic HTML allowed */
            introduction: string;
            /** @description ISO 639-1 code that represents the language used in introduction */
            language: string;
        };
        /**
         * LearningPathStatus
         * @description The publishing status of the learningpath
         * @enum {string}
         */
        LearningPathStatus: "PUBLISHED" | "PRIVATE" | "DELETED" | "UNLISTED";
        /**
         * LearningPathTagsDTO
         * @description Searchable tags for the learningpath
         */
        LearningPathTagsDTO: {
            /** @description The searchable tags. Must be plain text */
            tags: string[];
            /** @description ISO 639-1 code that represents the language used in tag */
            language: string;
        };
        /**
         * LearningPathV2DTO
         * @description Meta information for a learningpath
         */
        LearningPathV2DTO: {
            /**
             * Format: int64
             * @description The unique id of the learningpath
             */
            id: number;
            /**
             * Format: int32
             * @description The revision number for this learningpath
             */
            revision: number;
            /**
             * Format: int64
             * @description The id this learningpath is based on, if any
             */
            isBasedOn?: number;
            /** @description The title of the learningpath */
            title: components["schemas"]["TitleDTO"];
            /** @description The description of the learningpath */
            description: components["schemas"]["DescriptionDTO"];
            /** @description The full url to where the complete metainformation about the learningpath can be found */
            metaUrl: string;
            /** @description The learningsteps-summaries for this learningpath */
            learningsteps: components["schemas"]["LearningStepV2DTO"][];
            /** @description The full url to where the learningsteps can be found */
            learningstepUrl: string;
            coverPhoto?: components["schemas"]["CoverPhotoDTO"];
            /**
             * Format: int32
             * @description The duration of the learningpath in minutes
             */
            duration?: number;
            status: components["schemas"]["LearningPathStatus"];
            verificationStatus: components["schemas"]["VerificationStatus"];
            /** @description The date when this learningpath was created. */
            created: string;
            /** @description The date when this learningpath was last updated. */
            lastUpdated: string;
            tags: components["schemas"]["LearningPathTagsDTO"];
            /** @description Describes the copyright information for the learningpath */
            copyright: components["schemas"]["CopyrightDTO"];
            /** @description True if authenticated user may edit this learningpath */
            canEdit: boolean;
            /** @description The supported languages for this learningpath */
            supportedLanguages: string[];
            /** @description Id identifying the owner of the LearningPath */
            ownerId?: string;
            message?: components["schemas"]["MessageDTO"];
            /** @description The date when this learningpath was made available to the public. */
            madeAvailable?: string;
            /** @description Whether the owner of the learningpath is a MyNDLA user or not */
            isMyNDLAOwner: boolean;
            responsible?: components["schemas"]["ResponsibleDTO"];
            /** @description Information about comments attached to the learningpath */
            comments: components["schemas"]["CommentDTO"][];
            priority: components["schemas"]["Priority"];
            /** @description A list of revisions planned for the learningpath */
            revisions: components["schemas"]["RevisionMetaDTO"][];
            /** @description An introduction for the learningpath */
            introduction: components["schemas"]["IntroductionDTO"];
            /** @description A list of codes from GREP API connected to the article */
            grepCodes: string[];
        };
        /**
         * LearningStepV2DTO
         * @description Information about a learningstep
         */
        LearningStepV2DTO: {
            /**
             * Format: int64
             * @description The id of the learningstep
             */
            id: number;
            /**
             * Format: int32
             * @description The revision number for this learningstep
             */
            revision: number;
            /**
             * Format: int32
             * @description The sequence number for the step. The first step has seqNo 0.
             */
            seqNo: number;
            /** @description The title of the learningstep */
            title: components["schemas"]["TitleDTO"];
            /** @description The introduction of the learningstep */
            introduction?: components["schemas"]["IntroductionDTO"];
            /** @description The description of the learningstep */
            description?: components["schemas"]["DescriptionDTO"];
            embedUrl?: components["schemas"]["EmbedUrlV2DTO"];
            /**
             * Format: int64
             * @description The id of the article that this learningstep is associated with
             */
            articleId?: number;
            /**
             * Format: uuid
             * @description The id of the quiz that this learningstep is associated with
             */
            quizId?: string;
            /** @description Determines if the title of the step should be displayed in viewmode */
            showTitle: boolean;
            type: components["schemas"]["StepType"];
            /**
             * @deprecated
             * @description Describes the copyright information for the learningstep
             */
            license?: components["schemas"]["LicenseDTO"];
            /** @description Describes the copyright information for the learningstep */
            copyright?: components["schemas"]["CopyrightDTO"];
            /** @description The full url to where the complete metainformation about the learningstep can be found */
            metaUrl: string;
            /** @description True if authenticated user may edit this learningstep */
            canEdit: boolean;
            status: components["schemas"]["StepStatus"];
            /** @description The date when this learningstep was created. */
            created: string;
            /** @description The date when this learningstep was last updated. */
            lastUpdated: string;
            /** @description The supported languages of the learningstep */
            supportedLanguages: string[];
            /** @description Id identifying the owner of LearningStep */
            ownerId?: string;
        };
        /** LicenseDTO */
        LicenseDTO: {
            /** @description The name of the license */
            license: string;
            /** @description Description of the license */
            description?: string;
            /** @description Url to where the license can be found */
            url?: string;
        };
        /**
         * ListOfRobotDefinitionsDTO
         * @description DTO for listing all robot definitions
         */
        ListOfRobotDefinitionsDTO: {
            robots: components["schemas"]["RobotDefinitionDTO"][];
        };
        /** Map_Long */
        Map_Long: {
            [key: string]: number;
        };
        /** Map_Map_String_Long */
        Map_Map_String_Long: {
            [key: string]: components["schemas"]["Map_Long"];
        };
        /**
         * MessageDTO
         * @description Message set by administrator. Visible if administrator or owner of LearningPath
         */
        MessageDTO: {
            /** @description Message left on a learningpath by administrator */
            message: string;
            /** @description When the message was left */
            date: string;
        };
        /** MoveResourceDTO */
        MoveResourceDTO: {
            /**
             * Format: uuid
             * @description Folder to move from. Empty value indicates root-resource.
             */
            fromFolderId: string | null;
            /**
             * Format: uuid
             * @description Folder to move to. Empty value moves resource to root.
             */
            toFolderId: string | null;
            /**
             * Format: uuid
             * @description The resource to move
             */
            resourceId: string;
        };
        /** MoveResourcesDTO */
        MoveResourcesDTO: {
            /**
             * Format: uuid
             * @description Folder to move from. Empty value indicates root-resource.
             */
            fromFolderId: string | null;
            /**
             * Format: uuid
             * @description Folder to move to. Empty value moves resource to root.
             */
            toFolderId: string | null;
            /** @description The resources to move */
            resourceIds: string[];
        };
        /** MyNDLAGroupDTO */
        MyNDLAGroupDTO: {
            /** @description ID of the group */
            id: string;
            /** @description Name of the group */
            displayName: string;
            /** @description Is this the primary school */
            isPrimarySchool: boolean;
            /** @description ID of parent group */
            parentId?: string;
        };
        /** MyNDLAUserDTO */
        MyNDLAUserDTO: {
            /**
             * Format: int64
             * @description ID of the user
             */
            id: number;
            /** @description FeideID of the user */
            feideId: string;
            /** @description Username of the user */
            username: string;
            /** @description Email address of the user */
            email: string;
            /** @description Name of the user */
            displayName: string;
            /** @description Favorite subjects of the user */
            favoriteSubjects: string[];
            role: components["schemas"]["UserRole"];
            /** @description User root organization */
            organization: string;
            /** @description User groups */
            groups: components["schemas"]["MyNDLAGroupDTO"][];
            /** @description Whether arena is explicitly enabled for the user */
            arenaEnabled: boolean;
        };
        /**
         * NewAlternativeDTO
         * @description Input for creating an alternative
         */
        NewAlternativeDTO: {
            /** @description Answer text */
            text: string;
            /** @description Whether this alternative is correct */
            isCorrect: boolean;
        };
        /** NewFolderDTO */
        NewFolderDTO: {
            /** @description Folder name */
            name: string;
            /** @description Id of parent folder */
            parentId?: string;
            /** @description Status of the folder (private, shared) */
            status?: string;
            /** @description Description of the folder */
            description?: string;
        };
        /**
         * NewQuestionDTO
         * @description Input for creating a new question
         */
        NewQuestionDTO: {
            questionType: components["schemas"]["QuestionType"];
            /** @description Question text */
            title: string;
            /** @description Answer alternatives */
            alternatives: components["schemas"]["NewAlternativeDTO"][];
            /** @description Glossary pairs for MATCHING questions */
            glossaryPairs: components["schemas"]["GlossaryPairDTO"][];
            /** @description Whether an answer to this question is required */
            required: boolean;
            /** @description Whether the alternatives should be shown in random order */
            alternativesRandomOrder: boolean;
        };
        /**
         * NewQuizDTO
         * @description Input for creating a new quiz
         */
        NewQuizDTO: {
            /** @description Quiz title */
            title: string;
            /** @description Quiz description */
            description?: string;
            displaySettings?: components["schemas"]["DisplaySettings"];
        };
        /** NewResourceDTO */
        NewResourceDTO: {
            /** @description Type of the resource. (Article, Learningpath) */
            resourceType: components["schemas"]["ResourceType"];
            /** @description Relative path of this resource */
            path: string;
            /** @description List of tags */
            tags?: string[];
            /** @description The id of the resource, useful for fetching metadata for the resource */
            resourceId: string;
        };
        /**
         * NotFoundWithSupportedLanguages
         * @description Information about an error
         */
        NotFoundWithSupportedLanguages: {
            /** @description Code stating the type of error */
            code: string;
            /** @description Description of the error */
            description: string;
            /** @description When the error occurred */
            occurredAt: string;
            /** @description List of supported languages */
            supportedLanguages?: string[];
            /**
             * Format: int32
             * @description Numeric http status code
             */
            statusCode: number;
        };
        /** OwnerDTO */
        OwnerDTO: {
            /** @description Name of the owner */
            name: string;
            /**
             * Format: int64
             * @description ID of the owner
             */
            id: number;
        };
        /**
         * Priority
         * @description If the learningpath should be prioritized. Possible values are prioritized, on-hold, unspecified
         * @enum {string}
         */
        Priority: "prioritized" | "on-hold" | "unspecified";
        /**
         * QuestionAnswerDTO
         * @description Selected answer for a single question
         */
        QuestionAnswerDTO: {
            /**
             * Format: uuid
             * @description Question ID
             */
            questionId: string;
            /** @description Selected alternative IDs (SINGLE_CHOICE / MULTI_CHOICE) */
            selectedAlternativeIds: string[];
            /** @description Matched pairs (MATCHING): word -> definition */
            matchedPairs: components["schemas"]["GlossaryPairDTO"][];
        };
        /**
         * QuestionDTO
         * @description A question in a quiz
         */
        QuestionDTO: {
            /**
             * Format: uuid
             * @description Unique identifier
             */
            id: string;
            questionType: components["schemas"]["QuestionType"];
            /** @description The language of the question text */
            language: string;
            /** @description Question text */
            title: string;
            /** @description Answer alternatives (SINGLE_CHOICE / MULTI_CHOICE) */
            alternatives: components["schemas"]["AlternativeDTO"][];
            /** @description Glossary pairs (MATCHING) */
            glossaryPairs: components["schemas"]["GlossaryPairDTO"][];
            /** @description Whether an answer to this question is required */
            required: boolean;
            /** @description Whether the alternatives should be shown in random order */
            alternativesRandomOrder: boolean;
            /**
             * Format: int32
             * @description Position of the question in the quiz, starting at 0
             */
            sortOrder: number;
            /** @description Creation date */
            created: string;
            /** @description Last updated date */
            updated: string;
        };
        /**
         * QuestionResultDTO
         * @description Result of checking a single question
         */
        QuestionResultDTO: {
            /**
             * Format: uuid
             * @description Question ID
             */
            questionId: string;
            /** @description Whether the answer is fully correct */
            isCorrect: boolean;
            /**
             * Format: int32
             * @description Score for this question
             */
            score: number;
            /**
             * Format: int32
             * @description Maximum possible score
             */
            maxScore: number;
            /** @description IDs of the correct alternatives (revealed after check) */
            correctAlternativeIds: string[];
            /** @description Correct pairs (revealed after check for MATCHING) */
            correctPairs: components["schemas"]["GlossaryPairDTO"][];
        };
        /**
         * QuestionType
         * @description Question type
         * @enum {string}
         */
        QuestionType: "SINGLE_CHOICE" | "MULTI_CHOICE" | "MATCHING";
        /**
         * QuizDTO
         * @description A quiz
         */
        QuizDTO: {
            /**
             * Format: uuid
             * @description Unique identifier
             */
            id: string;
            /**
             * Format: int32
             * @description Revision number
             */
            revision: number;
            /** @description Quiz title */
            title: string;
            /** @description Quiz description */
            description?: string;
            /** @description The language of the title and description in this response */
            language: string;
            /** @description Questions in this quiz */
            questions: components["schemas"]["QuestionDTO"][];
            /** @description Status (PRIVATE, PUBLIC) */
            status: components["schemas"]["QuizStatus"];
            /** @description Creation date */
            created: string;
            /** @description Last updated date */
            updated: string;
            /** @description Date this quiz was made public */
            published?: string;
            displaySettings: components["schemas"]["DisplaySettings"];
            /** @description Languages this quiz supports */
            supportedLanguages: string[];
            /** @description Owner of the quiz */
            owner?: components["schemas"]["OwnerDTO"];
            /**
             * Format: int64
             * @description Number of times this quiz has been completed (checked with check-quiz)
             */
            completedCount: number;
            /** @description Whether the authenticated user has saved this quiz */
            isSaved: boolean;
        };
        /**
         * QuizResultDTO
         * @description Result of checking a full quiz
         */
        QuizResultDTO: {
            /**
             * Format: int32
             * @description Total score achieved
             */
            totalScore: number;
            /**
             * Format: int32
             * @description Maximum possible score
             */
            maxScore: number;
            /** @description Per-question results */
            results: components["schemas"]["QuestionResultDTO"][];
        };
        /**
         * QuizSearchResultDTO
         * @description Paginated list of quizzes
         */
        QuizSearchResultDTO: {
            /**
             * Format: int64
             * @description Total number of quizzes matching the query
             */
            totalCount: number;
            /**
             * Format: int32
             * @description Current page number
             */
            page: number;
            /**
             * Format: int32
             * @description Number of results per page
             */
            pageSize: number;
            /** @description Quiz results on this page */
            results: components["schemas"]["QuizDTO"][];
        };
        /**
         * QuizSort
         * @enum {string}
         */
        QuizSort: "-created" | "created" | "title" | "-title";
        /**
         * QuizStatsDTO
         * @description Stats for quizzes
         */
        QuizStatsDTO: {
            /**
             * Format: int64
             * @description The total number of created quizzes
             */
            total: number;
            /**
             * Format: int64
             * @description The number of public quizzes
             */
            publicQuizzes: number;
            /**
             * Format: int64
             * @description The total number of saved quizzes
             */
            saved: number;
            /**
             * Format: int64
             * @description The number of distinct quizzes that have been saved by at least one user
             */
            distinctSaved: number;
            /**
             * Format: int64
             * @description The number of quizzes that have been completed by at least one user
             */
            completed: number;
            /**
             * Format: int64
             * @description The total number of completions across all quizzes
             */
            completions: number;
            /**
             * Format: int64
             * @description The number of users that have created quizzes
             */
            usersWithQuizzes: number;
            /**
             * Format: int64
             * @description The number of users that have saved quizzes
             */
            usersWithSavedQuizzes: number;
        };
        /**
         * QuizStatus
         * @enum {string}
         */
        QuizStatus: "PRIVATE" | "PUBLIC";
        /** ResourceConnectionDTO */
        ResourceConnectionDTO: {
            /**
             * Format: uuid
             * @description The id of the resource this connection points to
             */
            resourceId: string;
            /**
             * Format: uuid
             * @description The id of the folder this connection points to
             */
            folderId?: string;
        };
        /** ResourceDTO */
        ResourceDTO: {
            /**
             * Format: uuid
             * @description Unique ID of the resource
             */
            id: string;
            /** @description Type of the resource. (Article, Learningpath) */
            resourceType: components["schemas"]["ResourceType"];
            /** @description Relative path of this resource */
            path: string;
            /** @description When the resource was created */
            created: string;
            /** @description List of tags */
            tags: string[];
            /** @description The id of the resource, useful for fetching metadata for the resource */
            resourceId: string;
            /**
             * Format: int32
             * @description The which rank the resource appears in a sorted sequence
             */
            rank?: number;
        };
        /** ResourceStatsDTO */
        ResourceStatsDTO: {
            /** @description The type of favourited resouce */
            type: string;
            /**
             * Format: int64
             * @description The number of favourited resource
             */
            number: number;
        };
        /**
         * ResourceType
         * @enum {string}
         */
        ResourceType: "article" | "audio" | "concept" | "image" | "learningpath" | "multidisciplinary" | "topic" | "video";
        /**
         * ResponsibleDTO
         * @description Object with data representing the editor responsible for this learningpath
         */
        ResponsibleDTO: {
            /** @description NDLA ID of responsible editor */
            responsibleId: string;
            /** @description Date of when the responsible editor was last updated */
            lastUpdated: string;
        };
        /**
         * RevisionMetaDTO
         * @description Information about the editorial notes
         */
        RevisionMetaDTO: {
            /** @description An unique uuid of the revision. If none supplied, one is generated. */
            id?: string;
            /** @description A date on which the article would need to be revised */
            revisionDate: string;
            /** @description Notes to keep track of what needs to happen before revision */
            note: string;
            /** @description Status of a revision, either 'revised' or 'needs-revision' */
            status: string;
        };
        /** RobotConfigurationDTO */
        RobotConfigurationDTO: {
            version: string;
            settings: components["schemas"]["RobotSettingsDTO"];
        };
        /**
         * RobotDefinitionDTO
         * @description DTO for creating a new robot definition
         */
        RobotDefinitionDTO: {
            /** @description The unique identifier of the robot */
            id: string;
            /** @description The status of the robot */
            status: components["schemas"]["RobotStatus"];
            /** @description The configuration details of the robot */
            configuration: components["schemas"]["RobotConfigurationDTO"];
            /** @description The date when the robot was created */
            created: string;
            /** @description The date when the robot was last updated */
            updated: string;
            /** @description The date when the robot was shared, if applicable */
            shared?: string;
        };
        /**
         * RobotSettingsDTO
         * @description DTO for robot settings
         */
        RobotSettingsDTO: {
            title: string;
            description?: string;
            systemprompt: string;
            question: string;
            temperature: string;
            model: string;
            voice: string;
        };
        /**
         * RobotStatus
         * @enum {string}
         */
        RobotStatus: "PRIVATE" | "SHARED" | "PUBLIC" | "PUBLISHED";
        /**
         * SingleResourceStatsDTO
         * @description Stats for single resource
         */
        SingleResourceStatsDTO: {
            /** @description The resource type */
            resourceType: string;
            /** @description Id of the resource */
            id: string;
            /**
             * Format: int64
             * @description The number of times the resource has been favorited
             */
            favourites: number;
        };
        /**
         * StatsDTO
         * @description Stats for my-ndla usage
         */
        StatsDTO: {
            /**
             * Format: int64
             * @description The total number of users registered
             */
            numberOfUsers: number;
            /**
             * Format: int64
             * @description The total number of created folders
             */
            numberOfFolders: number;
            /**
             * Format: int64
             * @description The total number of favourited resources
             */
            numberOfResources: number;
            /**
             * Format: int64
             * @description The total number of created tags
             */
            numberOfTags: number;
            /**
             * Format: int64
             * @description The total number of favourited subjects
             */
            numberOfSubjects: number;
            /**
             * Format: int64
             * @description The total number of shared folders
             */
            numberOfSharedFolders: number;
            /**
             * Format: int64
             * @description The total number of learning paths in My NDLA
             */
            numberOfMyNdlaLearningPaths: number;
            /** @description Stats for type resources */
            favouritedResources: components["schemas"]["ResourceStatsDTO"][];
            /** @description Stats for favourited resources */
            favourited: components["schemas"]["Map_Long"];
            users: components["schemas"]["UserStatsDTO"];
            quizzes: components["schemas"]["QuizStatsDTO"];
        };
        /**
         * StepStatus
         * @description The status of the learningstep
         * @enum {string}
         */
        StepStatus: "ACTIVE" | "DELETED";
        /**
         * StepType
         * @description The type of the step
         * @enum {string}
         */
        StepType: "ARTICLE" | "TEXT" | "EXTERNAL" | "QUIZ";
        /** TitleDTO */
        TitleDTO: {
            /** @description The title of the content. Must be plain text */
            title: string;
            /** @description ISO 639-1 code that represents the language used in title */
            language: string;
        };
        /**
         * UpdatedDisplaySettingsDTO
         * @description Display settings
         */
        UpdatedDisplaySettingsDTO: {
            /** @description Whether questions are shown in random order */
            randomOrder?: boolean;
            /** @description Whether a random subset of questions is shown */
            randomSubset?: boolean;
            /**
             * Format: int32
             * @description Number of questions to show if randomSubset is enabled
             */
            questionCount?: number;
            /** @description Whether answer alternatives are shown in random order for all questions */
            alternativesRandomOrder?: boolean;
        };
        /** UpdatedFolderDTO */
        UpdatedFolderDTO: {
            /** @description Id of parent folder */
            parentId?: string | null;
            /** @description Folder name */
            name?: string;
            /** @description Status of the folder (private, shared) */
            status?: string;
            /** @description Description of the folder */
            description?: string;
        };
        /** UpdatedMyNDLAUserDTO */
        UpdatedMyNDLAUserDTO: {
            /** @description Favorite subjects of the user */
            favoriteSubjects?: string[];
            /** @description Whether arena should explicitly be enabled for the user */
            arenaEnabled?: boolean;
        };
        /**
         * UpdatedQuestionDTO
         * @description Input for updating an existing question
         */
        UpdatedQuestionDTO: {
            questionType?: components["schemas"]["QuestionType"];
            /** @description Question text */
            title?: string;
            /** @description Answer alternatives (replaces all if provided) */
            alternatives?: components["schemas"]["NewAlternativeDTO"][];
            /** @description Glossary pairs (replaces all if provided) */
            glossaryPairs?: components["schemas"]["GlossaryPairDTO"][];
            /** @description Whether an answer to this question is required */
            required?: boolean;
            /** @description Whether the alternatives should be shown in random order */
            alternativesRandomOrder?: boolean;
            /**
             * Format: int32
             * @description New position of the question in the quiz, starting at 0. The other questions are shifted accordingly
             */
            sortOrder?: number;
        };
        /**
         * UpdatedQuizDTO
         * @description Input for updating a quiz
         */
        UpdatedQuizDTO: {
            /**
             * Format: int32
             * @description Revision number for optimistic locking
             */
            revision: number;
            /** @description Quiz title */
            title?: string;
            /** @description Quiz description */
            description?: string;
            displaySettings?: components["schemas"]["UpdatedDisplaySettingsDTO"];
        };
        /** UpdatedResourceDTO */
        UpdatedResourceDTO: {
            /** @description List of tags */
            tags?: string[];
            /** @description The id of the resource, useful for fetching metadata for the resource */
            resourceId?: string;
        };
        /**
         * UserFolderDTO
         * @description User folder data
         */
        UserFolderDTO: {
            /** @description The users own folders */
            folders: components["schemas"]["FolderDTO"][];
            /** @description The shared folder the user has saved */
            sharedFolders: components["schemas"]["FolderDTO"][];
        };
        /**
         * UserRole
         * @description User role
         * @enum {string}
         */
        UserRole: "employee" | "student";
        /**
         * UserStatsDTO
         * @description Stats for the users
         */
        UserStatsDTO: {
            /**
             * Format: int64
             * @description The total number of users
             */
            total: number;
            /**
             * Format: int64
             * @description The number of employees
             */
            employees: number;
            /**
             * Format: int64
             * @description The number of students
             */
            students: number;
            /**
             * Format: int64
             * @description The number of users with favourites
             */
            withFavourites: number;
            /**
             * Format: int64
             * @description The number of users with no favourites
             */
            noFavourites: number;
            /**
             * Format: int64
             * @description The number of users with learningpaths
             */
            withLearningpaths: number;
            /**
             * Format: int64
             * @description The number of users in the arena
             */
            arena: number;
        };
        /**
         * ValidationErrorBody
         * @description Information about an error
         */
        ValidationErrorBody: {
            /** @description Code stating the type of error */
            code: string;
            /** @description Description of the error */
            description: string;
            /** @description When the error occurred */
            occurredAt: string;
            /** @description List of validation messages */
            messages?: components["schemas"]["ValidationMessage"][];
            /**
             * Format: int32
             * @description Numeric http status code
             */
            statusCode: number;
        };
        /**
         * ValidationMessage
         * @description A message describing a validation error on a specific field
         */
        ValidationMessage: {
            /** @description The field the error occured in */
            field: string;
            /** @description The validation message */
            message: string;
        };
        /**
         * VerificationStatus
         * @description Verification status
         * @enum {string}
         */
        VerificationStatus: "EXTERNAL" | "CREATED_BY_NDLA" | "VERIFIED_BY_NDLA";
    };
    responses: never;
    parameters: never;
    requestBodies: never;
    headers: never;
    pathItems: never;
};
export type AllErrors = components['schemas']['AllErrors'];
export type AlternativeDTO = components['schemas']['AlternativeDTO'];
export type AuthorDTO = components['schemas']['AuthorDTO'];
export type BreadcrumbDTO = components['schemas']['BreadcrumbDTO'];
export type CheckQuizDTO = components['schemas']['CheckQuizDTO'];
export type CommentDTO = components['schemas']['CommentDTO'];
export type ConfigKey = components['schemas']['ConfigKey'];
export type ConfigMetaDTO = components['schemas']['ConfigMetaDTO'];
export type ConfigMetaRestrictedDTO = components['schemas']['ConfigMetaRestrictedDTO'];
export type ConfigMetaValueDTO = components['schemas']['ConfigMetaValueDTO'];
export type ContributorType = components['schemas']['ContributorType'];
export type CopyResourcesDTO = components['schemas']['CopyResourcesDTO'];
export type CopyrightDTO = components['schemas']['CopyrightDTO'];
export type CoverPhotoDTO = components['schemas']['CoverPhotoDTO'];
export type CreateRobotDefinitionDTO = components['schemas']['CreateRobotDefinitionDTO'];
export type DescriptionDTO = components['schemas']['DescriptionDTO'];
export type DisplaySettings = components['schemas']['DisplaySettings'];
export type EmbedUrlV2DTO = components['schemas']['EmbedUrlV2DTO'];
export type ErrorBody = components['schemas']['ErrorBody'];
export type ExportedUserDataDTO = components['schemas']['ExportedUserDataDTO'];
export type FeideAccessTokenDTO = components['schemas']['FeideAccessTokenDTO'];
export type FolderDTO = components['schemas']['FolderDTO'];
export type FolderDataDTO = components['schemas']['FolderDataDTO'];
export type FolderSortRequestDTO = components['schemas']['FolderSortRequestDTO'];
export type FolderStatus = components['schemas']['FolderStatus'];
export type GlossaryPairDTO = components['schemas']['GlossaryPairDTO'];
export type IntroductionDTO = components['schemas']['IntroductionDTO'];
export type LearningPathStatus = components['schemas']['LearningPathStatus'];
export type LearningPathTagsDTO = components['schemas']['LearningPathTagsDTO'];
export type LearningPathV2DTO = components['schemas']['LearningPathV2DTO'];
export type LearningStepV2DTO = components['schemas']['LearningStepV2DTO'];
export type LicenseDTO = components['schemas']['LicenseDTO'];
export type ListOfRobotDefinitionsDTO = components['schemas']['ListOfRobotDefinitionsDTO'];
export type Map_Long = components['schemas']['Map_Long'];
export type Map_Map_String_Long = components['schemas']['Map_Map_String_Long'];
export type MessageDTO = components['schemas']['MessageDTO'];
export type MoveResourceDTO = components['schemas']['MoveResourceDTO'];
export type MoveResourcesDTO = components['schemas']['MoveResourcesDTO'];
export type MyNDLAGroupDTO = components['schemas']['MyNDLAGroupDTO'];
export type MyNDLAUserDTO = components['schemas']['MyNDLAUserDTO'];
export type NewAlternativeDTO = components['schemas']['NewAlternativeDTO'];
export type NewFolderDTO = components['schemas']['NewFolderDTO'];
export type NewQuestionDTO = components['schemas']['NewQuestionDTO'];
export type NewQuizDTO = components['schemas']['NewQuizDTO'];
export type NewResourceDTO = components['schemas']['NewResourceDTO'];
export type NotFoundWithSupportedLanguages = components['schemas']['NotFoundWithSupportedLanguages'];
export type OwnerDTO = components['schemas']['OwnerDTO'];
export type Priority = components['schemas']['Priority'];
export type QuestionAnswerDTO = components['schemas']['QuestionAnswerDTO'];
export type QuestionDTO = components['schemas']['QuestionDTO'];
export type QuestionResultDTO = components['schemas']['QuestionResultDTO'];
export type QuestionType = components['schemas']['QuestionType'];
export type QuizDTO = components['schemas']['QuizDTO'];
export type QuizResultDTO = components['schemas']['QuizResultDTO'];
export type QuizSearchResultDTO = components['schemas']['QuizSearchResultDTO'];
export type QuizSort = components['schemas']['QuizSort'];
export type QuizStatsDTO = components['schemas']['QuizStatsDTO'];
export type QuizStatus = components['schemas']['QuizStatus'];
export type ResourceConnectionDTO = components['schemas']['ResourceConnectionDTO'];
export type ResourceDTO = components['schemas']['ResourceDTO'];
export type ResourceStatsDTO = components['schemas']['ResourceStatsDTO'];
export type ResourceType = components['schemas']['ResourceType'];
export type ResponsibleDTO = components['schemas']['ResponsibleDTO'];
export type RevisionMetaDTO = components['schemas']['RevisionMetaDTO'];
export type RobotConfigurationDTO = components['schemas']['RobotConfigurationDTO'];
export type RobotDefinitionDTO = components['schemas']['RobotDefinitionDTO'];
export type RobotSettingsDTO = components['schemas']['RobotSettingsDTO'];
export type RobotStatus = components['schemas']['RobotStatus'];
export type SingleResourceStatsDTO = components['schemas']['SingleResourceStatsDTO'];
export type StatsDTO = components['schemas']['StatsDTO'];
export type StepStatus = components['schemas']['StepStatus'];
export type StepType = components['schemas']['StepType'];
export type TitleDTO = components['schemas']['TitleDTO'];
export type UpdatedDisplaySettingsDTO = components['schemas']['UpdatedDisplaySettingsDTO'];
export type UpdatedFolderDTO = components['schemas']['UpdatedFolderDTO'];
export type UpdatedMyNDLAUserDTO = components['schemas']['UpdatedMyNDLAUserDTO'];
export type UpdatedQuestionDTO = components['schemas']['UpdatedQuestionDTO'];
export type UpdatedQuizDTO = components['schemas']['UpdatedQuizDTO'];
export type UpdatedResourceDTO = components['schemas']['UpdatedResourceDTO'];
export type UserFolderDTO = components['schemas']['UserFolderDTO'];
export type UserRole = components['schemas']['UserRole'];
export type UserStatsDTO = components['schemas']['UserStatsDTO'];
export type ValidationErrorBody = components['schemas']['ValidationErrorBody'];
export type ValidationMessage = components['schemas']['ValidationMessage'];
export type VerificationStatus = components['schemas']['VerificationStatus'];
export type $defs = Record<string, never>;
export interface operations {
    "getMyndla-apiV1Users": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["MyNDLAUserDTO"];
                };
            };
            400: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            401: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            403: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            404: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            default: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
        };
    };
    "putMyndla-apiV1Users": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        requestBody: {
            content: {
                "application/json": components["schemas"]["FeideAccessTokenDTO"];
            };
        };
        responses: {
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["MyNDLAUserDTO"];
                };
            };
            400: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            401: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            403: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            404: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            default: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
        };
    };
    "patchMyndla-apiV1Users": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        requestBody: {
            content: {
                "application/json": components["schemas"]["UpdatedMyNDLAUserDTO"];
            };
        };
        responses: {
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["MyNDLAUserDTO"];
                };
            };
            400: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            401: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            403: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            404: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            default: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
        };
    };
    "deleteMyndla-apiV1UsersDelete-personal-data": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            204: {
                headers: {
                    [name: string]: unknown;
                };
                content?: never;
            };
            400: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            401: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            403: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            404: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            default: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
        };
    };
    "getMyndla-apiV1UsersExport": {
        parameters: {
            query?: {
                /** @description Choose if the users learningpaths should be included in the export */
                "include-learningpaths"?: boolean;
            };
            header?: never;
            path?: never;
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ExportedUserDataDTO"];
                };
            };
            400: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            401: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            403: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            404: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            default: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
        };
    };
    "postMyndla-apiV1UsersImport": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        requestBody: {
            content: {
                "application/json": components["schemas"]["ExportedUserDataDTO"];
            };
        };
        responses: {
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ExportedUserDataDTO"];
                };
            };
            400: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            401: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            403: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            404: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            default: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
        };
    };
    "getMyndla-apiV1Stats": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["StatsDTO"];
                };
            };
            400: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            404: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            default: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
        };
    };
    "getMyndla-apiV1StatsFavorites": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["Map_Map_String_Long"];
                };
            };
            400: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            404: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            default: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
        };
    };
    "getMyndla-apiV1StatsFavoritesResourcetypeResourceids": {
        parameters: {
            query?: never;
            header?: never;
            path: {
                /** @description The type of the resource to look up. Comma separated list to support multidisciplinary. Possible values article, audio, concept, image, learningpath, multidisciplinary, topic, video */
                resourceType: string[];
                /** @description IDs of the resources to look up */
                resourceIds: string[];
            };
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["SingleResourceStatsDTO"][];
                };
            };
            400: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            404: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            default: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
        };
    };
    "getMyndla-apiV1ConfigConfig-key": {
        parameters: {
            query?: never;
            header?: never;
            path: {
                /** @description The of configuration value. Can only be one of 'MY_NDLA_WRITE_RESTRICTED' */
                "config-key": components["schemas"]["ConfigKey"];
            };
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ConfigMetaRestrictedDTO"];
                };
            };
            400: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            401: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            403: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            404: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            default: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
        };
    };
    "postMyndla-apiV1ConfigConfig-key": {
        parameters: {
            query?: never;
            header?: never;
            path: {
                /** @description The of configuration value. Can only be one of 'MY_NDLA_WRITE_RESTRICTED' */
                "config-key": components["schemas"]["ConfigKey"];
            };
            cookie?: never;
        };
        requestBody: {
            content: {
                "application/json": components["schemas"]["ConfigMetaValueDTO"];
            };
        };
        responses: {
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ConfigMetaDTO"];
                };
            };
            400: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            401: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            403: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            404: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            default: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
        };
    };
    "getMyndla-apiV1Folders": {
        parameters: {
            query?: {
                /** @description Choose if resources should be included in the response */
                "include-resources"?: boolean;
                /** @description Choose if sub-folders should be included in the response */
                "include-subfolders"?: boolean;
            };
            header?: never;
            path?: never;
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["UserFolderDTO"];
                };
            };
            400: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            401: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            403: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            404: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            default: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
        };
    };
    "postMyndla-apiV1Folders": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        requestBody: {
            content: {
                "application/json": components["schemas"]["NewFolderDTO"];
            };
        };
        responses: {
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["FolderDTO"];
                };
            };
            400: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            401: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            403: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            404: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            default: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
        };
    };
    "getMyndla-apiV1FoldersResources": {
        parameters: {
            query?: {
                /** @description Limit the number of results to this many elements */
                size?: number;
            };
            header?: never;
            path?: never;
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ResourceDTO"][];
                };
            };
            400: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            401: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            403: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            404: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            default: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
        };
    };
    "getMyndla-apiV1FoldersResourcesRecent": {
        parameters: {
            query?: {
                /** @description How many latest favorited resources to return */
                size?: number;
                /** @description Which resource types to exclude. If None all resource types are included. To provide multiple resource types, separate by comma (,). */
                exclude?: components["schemas"]["ResourceType"][];
            };
            header?: never;
            path?: never;
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ResourceDTO"][];
                };
            };
            400: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            401: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            403: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            404: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            default: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
        };
    };
    "getMyndla-apiV1FoldersFolder-id": {
        parameters: {
            query?: {
                /** @description Choose if resources should be included in the response */
                "include-resources"?: boolean;
                /** @description Choose if sub-folders should be included in the response */
                "include-subfolders"?: boolean;
            };
            header?: never;
            path: {
                /** @description The UUID of the folder */
                "folder-id": string;
            };
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["FolderDTO"];
                };
            };
            400: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            401: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            403: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            404: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            default: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
        };
    };
    "deleteMyndla-apiV1FoldersFolder-id": {
        parameters: {
            query?: never;
            header?: never;
            path: {
                /** @description The UUID of the folder */
                "folder-id": string;
            };
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            204: {
                headers: {
                    [name: string]: unknown;
                };
                content?: never;
            };
            400: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            401: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            403: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            404: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            default: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
        };
    };
    "patchMyndla-apiV1FoldersFolder-id": {
        parameters: {
            query?: never;
            header?: never;
            path: {
                /** @description The UUID of the folder */
                "folder-id": string;
            };
            cookie?: never;
        };
        requestBody: {
            content: {
                "application/json": components["schemas"]["UpdatedFolderDTO"];
            };
        };
        responses: {
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["FolderDTO"];
                };
            };
            400: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            401: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            403: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            404: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            default: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
        };
    };
    "getMyndla-apiV1FoldersResourcesConnections": {
        parameters: {
            query: {
                /** @description The path of the resource to check */
                path: string;
            };
            header?: never;
            path?: never;
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ResourceConnectionDTO"][];
                };
            };
            400: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            401: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            403: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            404: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            502: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            default: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
        };
    };
    "getMyndla-apiV1FoldersResourcesPath": {
        parameters: {
            query: {
                /** @description The path of the resource to check */
                path: string;
            };
            header?: never;
            path?: never;
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ResourceDTO"];
                };
            };
            400: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            401: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            403: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            404: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            default: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
        };
    };
    "getMyndla-apiV1FoldersResourcesTags": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": string[];
                };
            };
            400: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            401: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            403: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            404: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            default: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
        };
    };
    "getMyndla-apiV1FoldersResourcesHas-favorited": {
        parameters: {
            query: {
                /** @description The path of the resource to check */
                path: string;
            };
            header?: never;
            path?: never;
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": boolean;
                };
            };
            400: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            401: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            403: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            404: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            502: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            default: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
        };
    };
    "postMyndla-apiV1FoldersFolder-idResources": {
        parameters: {
            query?: never;
            header?: never;
            path: {
                /** @description The UUID of the folder */
                "folder-id": string;
            };
            cookie?: never;
        };
        requestBody: {
            content: {
                "application/json": components["schemas"]["NewResourceDTO"];
            };
        };
        responses: {
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ResourceDTO"];
                };
            };
            400: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            401: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            403: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            404: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            default: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
        };
    };
    "getMyndla-apiV1FoldersResourcesRoot": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ResourceDTO"][];
                };
            };
            400: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            401: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            403: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            404: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            default: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
        };
    };
    "postMyndla-apiV1FoldersResourcesRoot": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        requestBody: {
            content: {
                "application/json": components["schemas"]["NewResourceDTO"];
            };
        };
        responses: {
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ResourceDTO"];
                };
            };
            400: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            401: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            403: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            404: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            default: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
        };
    };
    "patchMyndla-apiV1FoldersResourcesResource-id": {
        parameters: {
            query?: never;
            header?: never;
            path: {
                /** @description The UUID of the resource */
                "resource-id": string;
            };
            cookie?: never;
        };
        requestBody: {
            content: {
                "application/json": components["schemas"]["UpdatedResourceDTO"];
            };
        };
        responses: {
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ResourceDTO"];
                };
            };
            400: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            401: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            403: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            404: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            default: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
        };
    };
    "deleteMyndla-apiV1FoldersFolder-idResourcesBatch": {
        parameters: {
            query?: never;
            header?: never;
            path: {
                /** @description The UUID of the folder */
                "folder-id": string;
            };
            cookie?: never;
        };
        requestBody: {
            content: {
                "application/json": string[];
            };
        };
        responses: {
            204: {
                headers: {
                    [name: string]: unknown;
                };
                content?: never;
            };
            400: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            401: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            403: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            404: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            502: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            default: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
        };
    };
    "deleteMyndla-apiV1FoldersFolder-idResourcesResource-id": {
        parameters: {
            query?: never;
            header?: never;
            path: {
                /** @description The UUID of the folder */
                "folder-id": string;
                /** @description The UUID of the resource */
                "resource-id": string;
            };
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            204: {
                headers: {
                    [name: string]: unknown;
                };
                content?: never;
            };
            400: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            401: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            403: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            404: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            502: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            default: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
        };
    };
    "deleteMyndla-apiV1FoldersResourcesRootBatch": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        requestBody: {
            content: {
                "application/json": string[];
            };
        };
        responses: {
            204: {
                headers: {
                    [name: string]: unknown;
                };
                content?: never;
            };
            400: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            401: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            403: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            404: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            502: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            default: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
        };
    };
    "deleteMyndla-apiV1FoldersResourcesRootResource-id": {
        parameters: {
            query?: never;
            header?: never;
            path: {
                /** @description The UUID of the resource */
                "resource-id": string;
            };
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            204: {
                headers: {
                    [name: string]: unknown;
                };
                content?: never;
            };
            400: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            401: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            403: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            404: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            502: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            default: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
        };
    };
    "getMyndla-apiV1FoldersSharedFolder-id": {
        parameters: {
            query?: never;
            header?: never;
            path: {
                /** @description The UUID of the folder */
                "folder-id": string;
            };
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["FolderDTO"];
                };
            };
            400: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            401: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            403: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            404: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            502: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            default: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
        };
    };
    "patchMyndla-apiV1FoldersSharedFolder-id": {
        parameters: {
            query: {
                /** @description Status of the folder */
                "folder-status": components["schemas"]["FolderStatus"];
            };
            header?: never;
            path: {
                /** @description The UUID of the folder */
                "folder-id": string;
            };
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": string[];
                };
            };
            400: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            401: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            403: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            404: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            502: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            default: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
        };
    };
    "postMyndla-apiV1FoldersCloneSource-folder-id": {
        parameters: {
            query?: {
                /** @description Destination UUID of the folder. If None it will be cloned as a root folder. */
                "destination-folder-id"?: string;
            };
            header?: never;
            path: {
                /** @description Source UUID of the folder. */
                "source-folder-id": string;
            };
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["FolderDTO"];
                };
            };
            400: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            401: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            403: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            404: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            502: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            default: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
        };
    };
    "putMyndla-apiV1FoldersSort-resourcesRoot": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        requestBody: {
            content: {
                "application/json": components["schemas"]["FolderSortRequestDTO"];
            };
        };
        responses: {
            204: {
                headers: {
                    [name: string]: unknown;
                };
                content?: never;
            };
            400: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            401: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            403: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            404: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            502: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            default: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
        };
    };
    "putMyndla-apiV1FoldersSort-resourcesFolder-id": {
        parameters: {
            query?: never;
            header?: never;
            path: {
                /** @description The UUID of the folder */
                "folder-id": string;
            };
            cookie?: never;
        };
        requestBody: {
            content: {
                "application/json": components["schemas"]["FolderSortRequestDTO"];
            };
        };
        responses: {
            204: {
                headers: {
                    [name: string]: unknown;
                };
                content?: never;
            };
            400: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            401: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            403: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            404: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            502: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            default: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
        };
    };
    "putMyndla-apiV1FoldersSort-subfolders": {
        parameters: {
            query?: {
                /** @description The UUID of the folder */
                "folder-id"?: string;
            };
            header?: never;
            path?: never;
            cookie?: never;
        };
        requestBody: {
            content: {
                "application/json": components["schemas"]["FolderSortRequestDTO"];
            };
        };
        responses: {
            204: {
                headers: {
                    [name: string]: unknown;
                };
                content?: never;
            };
            400: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            401: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            403: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            404: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            502: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            default: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
        };
    };
    "putMyndla-apiV1FoldersSort-saved": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        requestBody: {
            content: {
                "application/json": components["schemas"]["FolderSortRequestDTO"];
            };
        };
        responses: {
            204: {
                headers: {
                    [name: string]: unknown;
                };
                content?: never;
            };
            400: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            401: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            403: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            404: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            502: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            default: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
        };
    };
    "postMyndla-apiV1FoldersSharedFolder-idSave": {
        parameters: {
            query?: never;
            header?: never;
            path: {
                /** @description The UUID of the folder */
                "folder-id": string;
            };
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            204: {
                headers: {
                    [name: string]: unknown;
                };
                content?: never;
            };
            400: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            401: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            403: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            404: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            502: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            default: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
        };
    };
    "deleteMyndla-apiV1FoldersSharedFolder-idSave": {
        parameters: {
            query?: never;
            header?: never;
            path: {
                /** @description The UUID of the folder */
                "folder-id": string;
            };
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            204: {
                headers: {
                    [name: string]: unknown;
                };
                content?: never;
            };
            400: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            401: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            403: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            404: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            502: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            default: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
        };
    };
    "putMyndla-apiV1FoldersResourcesMove": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        requestBody: {
            content: {
                "application/json": components["schemas"]["MoveResourceDTO"];
            };
        };
        responses: {
            204: {
                headers: {
                    [name: string]: unknown;
                };
                content?: never;
            };
            400: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            401: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            403: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            404: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            default: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
        };
    };
    "putMyndla-apiV1FoldersResourcesMoveBatch": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        requestBody: {
            content: {
                "application/json": components["schemas"]["MoveResourcesDTO"];
            };
        };
        responses: {
            204: {
                headers: {
                    [name: string]: unknown;
                };
                content?: never;
            };
            400: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            401: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            403: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            404: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            default: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
        };
    };
    "putMyndla-apiV1FoldersResourcesCopyBatch": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        requestBody: {
            content: {
                "application/json": components["schemas"]["CopyResourcesDTO"];
            };
        };
        responses: {
            204: {
                headers: {
                    [name: string]: unknown;
                };
                content?: never;
            };
            400: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            401: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            403: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            404: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            default: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
        };
    };
    "getMyndla-apiV1Robots": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ListOfRobotDefinitionsDTO"];
                };
            };
            400: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            401: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            403: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            404: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            default: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
        };
    };
    "postMyndla-apiV1Robots": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        requestBody: {
            content: {
                "application/json": components["schemas"]["CreateRobotDefinitionDTO"];
            };
        };
        responses: {
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["RobotDefinitionDTO"];
                };
            };
            400: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            401: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            403: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            404: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            default: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
        };
    };
    "getMyndla-apiV1RobotsRobot-id": {
        parameters: {
            query?: never;
            header?: never;
            path: {
                "robot-id": string;
            };
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["RobotDefinitionDTO"];
                };
            };
            400: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            401: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            403: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            404: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            default: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
        };
    };
    "deleteMyndla-apiV1RobotsRobot-id": {
        parameters: {
            query?: never;
            header?: never;
            path: {
                "robot-id": string;
            };
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            204: {
                headers: {
                    [name: string]: unknown;
                };
                content?: never;
            };
            400: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            401: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            403: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            404: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            default: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
        };
    };
    "patchMyndla-apiV1RobotsRobot-id": {
        parameters: {
            query?: never;
            header?: never;
            path: {
                "robot-id": string;
            };
            cookie?: never;
        };
        requestBody: {
            content: {
                "application/json": components["schemas"]["CreateRobotDefinitionDTO"];
            };
        };
        responses: {
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["RobotDefinitionDTO"];
                };
            };
            400: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            401: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            403: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            404: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            default: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
        };
    };
    "putMyndla-apiV1RobotsRobot-idRobot-status": {
        parameters: {
            query?: never;
            header?: never;
            path: {
                "robot-id": string;
                "robot-status": components["schemas"]["RobotStatus"];
            };
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["RobotDefinitionDTO"];
                };
            };
            400: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            401: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            403: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            404: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            default: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
        };
    };
    "getMyndla-apiV1Quiz": {
        parameters: {
            query?: {
                /** @description The ISO 639-1 language code for the response. */
                language?: string;
                /** @description Number of results per page */
                pageSize?: number;
                /** @description Page number */
                page?: number;
                /** @description Sort order of the results. Supported values: -created, created, title, -title. Defaults to -created. */
                sort?: components["schemas"]["QuizSort"];
            };
            header?: never;
            path?: never;
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["QuizSearchResultDTO"];
                };
            };
            400: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            401: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            403: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            404: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            default: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
        };
    };
    "postMyndla-apiV1Quiz": {
        parameters: {
            query?: {
                /** @description The ISO 639-1 language code for the response. */
                language?: string;
            };
            header?: never;
            path?: never;
            cookie?: never;
        };
        requestBody: {
            content: {
                "application/json": components["schemas"]["NewQuizDTO"];
            };
        };
        responses: {
            201: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["QuizDTO"];
                };
            };
            400: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            401: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            403: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            404: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            default: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
        };
    };
    "getMyndla-apiV1QuizSaved": {
        parameters: {
            query?: {
                /** @description The ISO 639-1 language code for the response. */
                language?: string;
                /** @description Number of results per page */
                pageSize?: number;
                /** @description Page number */
                page?: number;
                /** @description Sort order of the results. The created sorts are by when the quiz was saved. Supported values: -created, created, title, -title. Defaults to -created. */
                sort?: components["schemas"]["QuizSort"];
            };
            header?: never;
            path?: never;
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["QuizSearchResultDTO"];
                };
            };
            400: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            401: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            403: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            404: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            default: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
        };
    };
    "getMyndla-apiV1QuizQuiz-id": {
        parameters: {
            query?: {
                /** @description The ISO 639-1 language code for the response. */
                language?: string;
            };
            header?: never;
            path: {
                /** @description The UUID of the quiz */
                "quiz-id": string;
            };
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["QuizDTO"];
                };
            };
            400: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            401: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            403: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            404: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            default: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
        };
    };
    "putMyndla-apiV1QuizQuiz-id": {
        parameters: {
            query?: {
                /** @description The ISO 639-1 language code for the response. */
                language?: string;
            };
            header?: never;
            path: {
                /** @description The UUID of the quiz */
                "quiz-id": string;
            };
            cookie?: never;
        };
        requestBody: {
            content: {
                "application/json": components["schemas"]["UpdatedQuizDTO"];
            };
        };
        responses: {
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["QuizDTO"];
                };
            };
            400: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            401: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            403: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            404: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            default: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
        };
    };
    "deleteMyndla-apiV1QuizQuiz-id": {
        parameters: {
            query?: never;
            header?: never;
            path: {
                /** @description The UUID of the quiz */
                "quiz-id": string;
            };
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            204: {
                headers: {
                    [name: string]: unknown;
                };
                content?: never;
            };
            400: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            401: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            403: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            404: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            default: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
        };
    };
    "putMyndla-apiV1QuizQuiz-idStatusStatus": {
        parameters: {
            query?: {
                /** @description The ISO 639-1 language code for the response. */
                language?: string;
            };
            header?: never;
            path: {
                /** @description The UUID of the quiz */
                "quiz-id": string;
                /** @description New status of the quiz */
                status: components["schemas"]["QuizStatus"];
            };
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["QuizDTO"];
                };
            };
            400: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            401: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            403: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            404: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            default: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
        };
    };
    "postMyndla-apiV1QuizQuiz-idClone": {
        parameters: {
            query?: {
                /** @description The ISO 639-1 language code for the response. */
                language?: string;
            };
            header?: never;
            path: {
                /** @description The UUID of the quiz */
                "quiz-id": string;
            };
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["QuizDTO"];
                };
            };
            400: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            401: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            403: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            404: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            default: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
        };
    };
    "postMyndla-apiV1QuizQuiz-idSave": {
        parameters: {
            query?: never;
            header?: never;
            path: {
                /** @description The UUID of the quiz */
                "quiz-id": string;
            };
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            204: {
                headers: {
                    [name: string]: unknown;
                };
                content?: never;
            };
            400: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            401: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            403: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            404: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            default: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
        };
    };
    "deleteMyndla-apiV1QuizQuiz-idSave": {
        parameters: {
            query?: never;
            header?: never;
            path: {
                /** @description The UUID of the quiz */
                "quiz-id": string;
            };
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            204: {
                headers: {
                    [name: string]: unknown;
                };
                content?: never;
            };
            400: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            401: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            403: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            404: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            default: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
        };
    };
    "postMyndla-apiV1QuizQuiz-idQuestions": {
        parameters: {
            query?: {
                /** @description The ISO 639-1 language code for the response. */
                language?: string;
            };
            header?: never;
            path: {
                /** @description The UUID of the quiz */
                "quiz-id": string;
            };
            cookie?: never;
        };
        requestBody: {
            content: {
                "application/json": components["schemas"]["NewQuestionDTO"];
            };
        };
        responses: {
            201: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["QuizDTO"];
                };
            };
            400: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            401: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            403: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            404: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            default: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
        };
    };
    "putMyndla-apiV1QuizQuiz-idQuestionsQuestion-id": {
        parameters: {
            query?: {
                /** @description The ISO 639-1 language code for the response. */
                language?: string;
            };
            header?: never;
            path: {
                /** @description The UUID of the quiz */
                "quiz-id": string;
                /** @description Id of the question */
                "question-id": string;
            };
            cookie?: never;
        };
        requestBody: {
            content: {
                "application/json": components["schemas"]["UpdatedQuestionDTO"];
            };
        };
        responses: {
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["QuizDTO"];
                };
            };
            400: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            401: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            403: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            404: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            default: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
        };
    };
    "deleteMyndla-apiV1QuizQuiz-idQuestionsQuestion-id": {
        parameters: {
            query?: {
                /** @description The ISO 639-1 language code for the response. */
                language?: string;
            };
            header?: never;
            path: {
                /** @description The UUID of the quiz */
                "quiz-id": string;
                /** @description Id of the question */
                "question-id": string;
            };
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["QuizDTO"];
                };
            };
            400: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            401: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            403: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            404: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            default: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
        };
    };
    "postMyndla-apiV1QuizQuiz-idCheck-answer": {
        parameters: {
            query?: never;
            header?: never;
            path: {
                /** @description The UUID of the quiz */
                "quiz-id": string;
            };
            cookie?: never;
        };
        requestBody: {
            content: {
                "application/json": components["schemas"]["QuestionAnswerDTO"];
            };
        };
        responses: {
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["QuestionResultDTO"];
                };
            };
            400: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            401: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            403: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            404: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            default: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
        };
    };
    "postMyndla-apiV1QuizQuiz-idCheck-quiz": {
        parameters: {
            query?: never;
            header?: never;
            path: {
                /** @description The UUID of the quiz */
                "quiz-id": string;
            };
            cookie?: never;
        };
        requestBody: {
            content: {
                "application/json": components["schemas"]["CheckQuizDTO"];
            };
        };
        responses: {
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["QuizResultDTO"];
                };
            };
            400: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            401: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            403: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            404: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
            default: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AllErrors"];
                };
            };
        };
    };
}
type FlattenedDeepRequired<T> = {
    [K in keyof T]-?: FlattenedDeepRequired<T[K] extends unknown[] | undefined | null ? Extract<T[K], unknown[]>[number] : T[K]>;
};
type ReadonlyArray<T> = [
    Exclude<T, undefined>
] extends [
    unknown[]
] ? Readonly<Exclude<T, undefined>> : Readonly<Exclude<T, undefined>[]>;
export const configKeyValues: ReadonlyArray<FlattenedDeepRequired<components>["schemas"]["ConfigKey"]> = ["MY_NDLA_WRITE_RESTRICTED"];
export const contributorTypeValues: ReadonlyArray<FlattenedDeepRequired<components>["schemas"]["ContributorType"]> = ["artist", "cowriter", "compiler", "composer", "correction", "director", "distributor", "editorial", "facilitator", "idea", "illustrator", "linguistic", "originator", "photographer", "processor", "publisher", "reader", "rightsholder", "scriptwriter", "supplier", "translator", "writer"];
export const folderStatusValues: ReadonlyArray<FlattenedDeepRequired<components>["schemas"]["FolderStatus"]> = ["private", "shared"];
export const learningPathStatusValues: ReadonlyArray<FlattenedDeepRequired<components>["schemas"]["LearningPathStatus"]> = ["PUBLISHED", "PRIVATE", "DELETED", "UNLISTED"];
export const priorityValues: ReadonlyArray<FlattenedDeepRequired<components>["schemas"]["Priority"]> = ["prioritized", "on-hold", "unspecified"];
export const questionTypeValues: ReadonlyArray<FlattenedDeepRequired<components>["schemas"]["QuestionType"]> = ["SINGLE_CHOICE", "MULTI_CHOICE", "MATCHING"];
export const quizSortValues: ReadonlyArray<FlattenedDeepRequired<components>["schemas"]["QuizSort"]> = ["-created", "created", "title", "-title"];
export const quizStatusValues: ReadonlyArray<FlattenedDeepRequired<components>["schemas"]["QuizStatus"]> = ["PRIVATE", "PUBLIC"];
export const resourceTypeValues: ReadonlyArray<FlattenedDeepRequired<components>["schemas"]["ResourceType"]> = ["article", "audio", "concept", "image", "learningpath", "multidisciplinary", "topic", "video"];
export const robotStatusValues: ReadonlyArray<FlattenedDeepRequired<components>["schemas"]["RobotStatus"]> = ["PRIVATE", "SHARED", "PUBLIC", "PUBLISHED"];
export const stepStatusValues: ReadonlyArray<FlattenedDeepRequired<components>["schemas"]["StepStatus"]> = ["ACTIVE", "DELETED"];
export const stepTypeValues: ReadonlyArray<FlattenedDeepRequired<components>["schemas"]["StepType"]> = ["ARTICLE", "TEXT", "EXTERNAL", "QUIZ"];
export const userRoleValues: ReadonlyArray<FlattenedDeepRequired<components>["schemas"]["UserRole"]> = ["employee", "student"];
export const verificationStatusValues: ReadonlyArray<FlattenedDeepRequired<components>["schemas"]["VerificationStatus"]> = ["EXTERNAL", "CREATED_BY_NDLA", "VERIFIED_BY_NDLA"];
