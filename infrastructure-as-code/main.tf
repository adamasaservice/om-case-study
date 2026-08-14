variable "files" {
  default = ["0", "2", "3", "4"]
}

resource "local_file" "foo" {
  for_each = toset(var.files)
  content  = "# Some content for file ${each.key}"
  filename = "file${each.key}.txt"
}

