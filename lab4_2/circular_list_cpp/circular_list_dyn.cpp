

#include <cstdlib>
#include <cstring>

extern "C" {

// ─── Структура узла ────────────────────────────────────────────────────────
struct Node {
    int data;
    Node* next;
};

// ─── Дескриптор списка ─────────────────────────────────────────────────────
struct CList {
    Node* head;
    int   size;
};

// ─── Создать новый список ─────────────────────────────────────────────────
CList* clist_create() {
    CList* L = new CList;
    L->head = nullptr;
    L->size = 0;
    return L;
}

// ─── Уничтожить список ────────────────────────────────────────────────────
void clist_destroy(CList* L) {
    if (!L) return;
    if (L->head) {
        Node* cur  = L->head;
        Node* next;
        do {
            next = cur->next;
            delete cur;
            cur  = next;
        } while (cur != L->head);
    }
    delete L;
}

// ─── Размер ───────────────────────────────────────────────────────────────
int clist_size(CList* L) {
    return L ? L->size : 0;
}

// ─── Вставка (pos: 1-based; pos>size → в конец) ──────────────────────────
// Возвращает 0 при успехе, -1 при ошибке.
int clist_insert(CList* L, int pos, int value) {
    if (!L) return -1;
    Node* nn = new Node{ value, nullptr };
    if (L->head == nullptr) {
        nn->next = nn;
        L->head  = nn;
        L->size  = 1;
        return 0;
    }
    int sz = L->size;
    if (pos < 1) pos = 1;
    if (pos > sz) pos = sz + 1;

    if (pos == 1) {
        // Найти последний узел
        Node* last = L->head;
        while (last->next != L->head) last = last->next;
        nn->next   = L->head;
        last->next = nn;
        L->head    = nn;
        L->size++;
        return 0;
    }
    // Найти (pos-1)-й узел
    Node* prev = L->head;
    for (int i = 1; i < pos - 1; ++i) prev = prev->next;
    nn->next   = prev->next;
    prev->next = nn;
    L->size++;
    return 0;
}

// ─── Получить элемент по позиции (1-based) ────────────────────────────────
// Возвращает INT_MIN при ошибке.
int clist_get(CList* L, int pos) {
    if (!L || L->size == 0 || pos < 1 || pos > L->size)
        return (int)0x80000000; // INT_MIN — признак ошибки
    Node* cur = L->head;
    for (int i = 1; i < pos; ++i) cur = cur->next;
    return cur->data;
}

// ─── Удалить по позиции (1-based) ─────────────────────────────────────────
// Возвращает удалённое значение или INT_MIN при ошибке.
int clist_delete(CList* L, int pos) {
    if (!L || L->size == 0 || pos < 1 || pos > L->size)
        return (int)0x80000000;

    Node* target;
    int   val;

    if (L->size == 1) {
        target = L->head;
        val    = target->data;
        delete target;
        L->head = nullptr;
        L->size = 0;
        return val;
    }

    if (pos == 1) {
        Node* last = L->head;
        while (last->next != L->head) last = last->next;
        target     = L->head;
        val        = target->data;
        last->next = target->next;
        L->head    = target->next;
        delete target;
        L->size--;
        return val;
    }

    Node* prev = L->head;
    for (int i = 1; i < pos - 1; ++i) prev = prev->next;
    target     = prev->next;
    val        = target->data;
    prev->next = target->next;
    delete target;
    L->size--;
    return val;
}

// ─── Очистить список ──────────────────────────────────────────────────────
void clist_clear(CList* L) {
    if (!L || !L->head) return;
    Node* cur  = L->head;
    Node* next;
    do {
        next = cur->next;
        delete cur;
        cur  = next;
    } while (cur != L->head);
    L->head = nullptr;
    L->size = 0;
}

// ─── Скопировать все элементы в буфер (caller выделяет: int[size]) ────────
// Возвращает количество записанных элементов.
int clist_to_array(CList* L, int* buf, int buf_size) {
    if (!L || !buf || L->size == 0) return 0;
    int n    = (L->size < buf_size) ? L->size : buf_size;
    Node* cur = L->head;
    for (int i = 0; i < n; ++i) {
        buf[i] = cur->data;
        cur    = cur->next;
    }
    return n;
}

} // extern "C"
