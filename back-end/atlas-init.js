// Conectar ao banco de dados
db = db.getSiblingDB('nuuvik');

// Criar coleções
db.createCollection('users');
db.createCollection('refresh_tokens');

// Criar índices
db.users.createIndex({ "email": 1 }, { unique: true });
db.refresh_tokens.createIndex({ "token": 1 }, { unique: true });
db.refresh_tokens.createIndex({ "user_id": 1 });

// Verificar se as coleções foram criadas
print("Coleções criadas:");
db.getCollectionNames().forEach(function(collectionName) {
    print("- " + collectionName);
});

// Verificar se os índices foram criados
print("\nÍndices criados:");
db.users.getIndexes().forEach(function(index) {
    print("- " + index.name + " em users");
});
db.refresh_tokens.getIndexes().forEach(function(index) {
    print("- " + index.name + " em refresh_tokens");
}); 