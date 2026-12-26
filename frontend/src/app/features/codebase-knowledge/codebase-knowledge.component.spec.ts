import { ComponentFixture, TestBed } from '@angular/core/testing';

import { CodebaseKnowledgeComponent } from './codebase-knowledge.component';

describe('CodebaseKnowledgeComponent', () => {
  let component: CodebaseKnowledgeComponent;
  let fixture: ComponentFixture<CodebaseKnowledgeComponent>;

  beforeEach(async () => {
    await TestBed.configureTestingModule({
      imports: [CodebaseKnowledgeComponent]
    })
    .compileComponents();
    
    fixture = TestBed.createComponent(CodebaseKnowledgeComponent);
    component = fixture.componentInstance;
    fixture.detectChanges();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });
});
